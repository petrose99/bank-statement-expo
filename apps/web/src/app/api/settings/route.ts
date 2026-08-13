import { NextResponse } from "next/server";
import { auth } from "@/lib/auth";
import { prisma } from "@/lib/db";
import { checkQuota } from "@/lib/metering";

export async function GET() {
  const session = await auth();
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const user = await prisma.user.findUnique({
    where: { id: session.user.id },
    select: { name: true, email: true, plan: true },
  });

  if (!user) {
    return NextResponse.json({ error: "User not found" }, { status: 404 });
  }

  const quota = await checkQuota(session.user.id, user.plan, 0);

  return NextResponse.json({
    profile: {
      name: user.name,
      email: user.email,
      plan: user.plan,
    },
    usage: { used: quota.used, limit: quota.limit },
  });
}

export async function PATCH(request: Request) {
  const session = await auth();
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const body = await request.json();
  const { name } = body;

  if (typeof name !== "string") {
    return NextResponse.json({ error: "Invalid name" }, { status: 400 });
  }

  const user = await prisma.user.update({
    where: { id: session.user.id },
    data: { name: name.trim() || null },
    select: { name: true, email: true, plan: true },
  });

  return NextResponse.json({
    profile: {
      name: user.name,
      email: user.email,
      plan: user.plan,
    },
  });
}
