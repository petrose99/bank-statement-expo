import { prisma } from "./db";
import { deleteFile } from "./storage";

export async function cleanupExpiredConversions() {
  const expired = await prisma.conversion.findMany({
    where: { expiresAt: { lte: new Date() } },
    select: { id: true, resultKey: true },
  });

  for (const conv of expired) {
    if (conv.resultKey) {
      deleteFile(conv.resultKey);
    }
  }

  await prisma.conversion.deleteMany({
    where: { expiresAt: { lte: new Date() } },
  });

  return expired.length;
}
