import { NextResponse } from "next/server";
import { auth } from "@/lib/auth";
import { prisma } from "@/lib/db";
import { HubSpotClient } from "@/lib/crm/hubspot";
import { SalesforceClient } from "@/lib/crm/salesforce";

export async function GET() {
  const session = await auth();
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const integrations = await prisma.crmIntegration.findMany({
    where: { userId: session.user.id },
    select: {
      id: true,
      provider: true,
      instanceUrl: true,
      createdAt: true,
    },
  });

  return NextResponse.json({ integrations });
}

export async function POST(request: Request) {
  const session = await auth();
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const body = await request.json();
  const { provider, accessToken, refreshToken, instanceUrl } = body;

  if (!provider || !accessToken) {
    return NextResponse.json({ error: "Provider and access token are required" }, { status: 400 });
  }

  if (!["hubspot", "salesforce"].includes(provider)) {
    return NextResponse.json({ error: "Unsupported provider" }, { status: 400 });
  }

  if (provider === "salesforce" && !instanceUrl) {
    return NextResponse.json({ error: "Instance URL required for Salesforce" }, { status: 400 });
  }

  let connected = false;
  try {
    if (provider === "hubspot") {
      const client = new HubSpotClient(accessToken);
      connected = await client.testConnection();
    } else {
      const client = new SalesforceClient(accessToken, instanceUrl);
      connected = await client.testConnection();
    }
  } catch {
    return NextResponse.json({ error: "Could not connect to CRM" }, { status: 400 });
  }

  if (!connected) {
    return NextResponse.json({ error: "CRM connection test failed. Check your credentials." }, { status: 400 });
  }

  const integration = await prisma.crmIntegration.upsert({
    where: {
      userId_provider: { userId: session.user.id, provider },
    },
    update: {
      accessToken,
      refreshToken: refreshToken || null,
      instanceUrl: instanceUrl || null,
    },
    create: {
      userId: session.user.id,
      provider,
      accessToken,
      refreshToken: refreshToken || null,
      instanceUrl: instanceUrl || null,
    },
  });

  return NextResponse.json({
    id: integration.id,
    provider: integration.provider,
    connected: true,
  }, { status: 201 });
}

export async function DELETE(request: Request) {
  const session = await auth();
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { searchParams } = new URL(request.url);
  const provider = searchParams.get("provider");

  if (!provider) {
    return NextResponse.json({ error: "Provider is required" }, { status: 400 });
  }

  await prisma.crmIntegration.deleteMany({
    where: { userId: session.user.id, provider: provider as "hubspot" | "salesforce" },
  });

  return NextResponse.json({ success: true });
}
