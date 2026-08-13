import { prisma } from "./db";

const PLAN_LIMITS: Record<string, number> = {
  free: 15,
  starter: 500,
  pro: 2000,
  enterprise: Infinity,
};

function currentMonth(): string {
  const now = new Date();
  return `${now.getFullYear()}${String(now.getMonth() + 1).padStart(2, "0")}`;
}

export async function checkQuota(userId: string, plan: string, pagesToAdd: number) {
  const limit = PLAN_LIMITS[plan] ?? 15;
  const yyyymm = currentMonth();

  const usage = await prisma.usageMonthly.findUnique({
    where: { userId_yyyymm: { userId, yyyymm } },
  });

  const used = usage?.pagesUsed ?? 0;
  if (used + pagesToAdd > limit) {
    return { allowed: false, used, limit, remaining: limit - used };
  }
  return { allowed: true, used, limit, remaining: limit - used };
}

export async function recordUsage(userId: string, pages: number) {
  const yyyymm = currentMonth();
  await prisma.usageMonthly.upsert({
    where: { userId_yyyymm: { userId, yyyymm } },
    update: { pagesUsed: { increment: pages } },
    create: { userId, yyyymm, pagesUsed: pages },
  });
}
