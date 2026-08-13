import { NextResponse } from "next/server";
import { auth } from "@/lib/auth";
import { prisma } from "@/lib/db";
import { HubSpotClient } from "@/lib/crm/hubspot";
import { SalesforceClient } from "@/lib/crm/salesforce";
import type { CrmClient } from "@/lib/crm/types";
import type { Statement } from "@shared/types";

export async function POST(
  request: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  const session = await auth();
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { id } = await params;

  const conversion = await prisma.conversion.findFirst({
    where: { id, userId: session.user.id, status: "completed" },
  });

  if (!conversion) {
    return NextResponse.json({ error: "Conversion not found or not completed" }, { status: 404 });
  }

  const body = await request.json();
  const provider = body.provider as string;

  if (!provider || !["hubspot", "salesforce"].includes(provider)) {
    return NextResponse.json({ error: "Valid provider required (hubspot or salesforce)" }, { status: 400 });
  }

  const integration = await prisma.crmIntegration.findFirst({
    where: { userId: session.user.id, provider: provider as "hubspot" | "salesforce" },
  });

  if (!integration) {
    return NextResponse.json({ error: `No ${provider} integration configured` }, { status: 400 });
  }

  let client: CrmClient;
  if (provider === "hubspot") {
    client = new HubSpotClient(integration.accessToken);
  } else {
    client = new SalesforceClient(integration.accessToken, integration.instanceUrl!);
  }

  const statement = body.statement as Statement;
  if (!statement) {
    return NextResponse.json({ error: "Statement data required" }, { status: 400 });
  }

  const result = await client.pushStatement(statement, id);

  await prisma.crmPushLog.create({
    data: {
      conversionId: id,
      crmIntegrationId: integration.id,
      status: result.success ? "success" : "failed",
      error: result.error || null,
    },
  });

  if (!result.success) {
    return NextResponse.json({ error: result.error || "CRM push failed" }, { status: 500 });
  }

  return NextResponse.json({
    success: true,
    externalId: result.externalId,
    provider,
  });
}
