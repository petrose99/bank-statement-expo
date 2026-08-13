import { NextResponse } from "next/server";
import { auth } from "@/lib/auth";
import { prisma } from "@/lib/db";
import { checkQuota, recordUsage } from "@/lib/metering";
import { parseForReview, exportAfterReview } from "@/lib/parserClient";
import { saveFile } from "@/lib/storage";
import { validateUpload } from "@/lib/validation";
import { randomUUID } from "crypto";

export async function POST(request: Request) {
  try {
    const session = await auth();
    if (!session?.user?.id) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const formData = await request.formData();
    const file = formData.get("file") as File | null;
    const password = formData.get("password") as string | undefined;

    if (!file) {
      return NextResponse.json({ error: "No file provided." }, { status: 400 });
    }

    const validation = validateUpload(file);
    if (!validation.valid) {
      return NextResponse.json({ error: validation.error }, { status: 400 });
    }

    const user = await prisma.user.findUnique({
      where: { id: session.user.id },
      select: { plan: true },
    });
    const plan = user?.plan ?? "free";

    const arrayBuf = await file.arrayBuffer();
    const buffer = Buffer.from(arrayBuf);
    const estimatedPages = Math.max(1, Math.ceil(buffer.byteLength / 50_000));

    const quota = await checkQuota(session.user.id, plan, estimatedPages);
    if (!quota.allowed) {
      return NextResponse.json(
        { error: `Monthly page limit reached. ${quota.remaining} pages remaining.` },
        { status: 429 }
      );
    }

    const result = await parseForReview(buffer, file.name, password || undefined);
    const pageCount = estimatedPages;

    if (!result.needs_review) {
      const zipBuffer = await exportAfterReview(result.statement);
      const resultKey = `${session.user.id}/${randomUUID()}.zip`;
      saveFile(resultKey, zipBuffer);

      const conversion = await prisma.conversion.create({
        data: {
          userId: session.user.id,
          filename: file.name,
          bankDetected: result.statement.bank_id ?? null,
          pageCount,
          resultKey,
          status: "completed",
          reconciled: result.statement.reconciled ?? false,
          warnings: result.statement.reconciliation_warnings ?? [],
          extractionMethod: result.extraction_method,
          overallConfidence: result.confidence.overall,
          expiresAt: new Date(Date.now() + 24 * 60 * 60 * 1000),
        },
      });

      await recordUsage(session.user.id, pageCount);

      return NextResponse.json({
        id: conversion.id,
        bankDetected: conversion.bankDetected,
        pageCount,
        reconciled: conversion.reconciled,
        warnings: conversion.warnings,
        extractionMethod: result.extraction_method,
        confidence: result.confidence.overall,
        needsReview: false,
      }, { status: 201 });
    }

    const conversion = await prisma.conversion.create({
      data: {
        userId: session.user.id,
        filename: file.name,
        bankDetected: result.statement.bank_id ?? null,
        pageCount,
        status: "review",
        reconciled: result.statement.reconciled ?? false,
        warnings: result.statement.reconciliation_warnings ?? [],
        extractionMethod: result.extraction_method,
        overallConfidence: result.confidence.overall,
        reviewData: JSON.parse(JSON.stringify(result)),
        expiresAt: new Date(Date.now() + 24 * 60 * 60 * 1000),
      },
    });

    await recordUsage(session.user.id, pageCount);

    return NextResponse.json({
      id: conversion.id,
      bankDetected: conversion.bankDetected,
      pageCount,
      extractionMethod: result.extraction_method,
      confidence: result.confidence.overall,
      needsReview: true,
      warnings: result.warnings,
      reviewData: result,
    }, { status: 201 });
  } catch (err: unknown) {
    const message = err instanceof Error ? err.message : "Conversion failed.";
    return NextResponse.json({ error: message }, { status: 500 });
  }
}

export async function GET() {
  try {
    const session = await auth();
    if (!session?.user?.id) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const conversions = await prisma.conversion.findMany({
      where: { userId: session.user.id },
      orderBy: { createdAt: "desc" },
      take: 50,
      select: {
        id: true,
        filename: true,
        bankDetected: true,
        status: true,
        reconciled: true,
        extractionMethod: true,
        overallConfidence: true,
        createdAt: true,
      },
    });

    const user = await prisma.user.findUnique({
      where: { id: session.user.id },
      select: { plan: true },
    });

    const quota = await checkQuota(session.user.id, user?.plan ?? "free", 0);

    return NextResponse.json({
      conversions,
      usage: { used: quota.used, limit: quota.limit },
    });
  } catch {
    return NextResponse.json({ error: "Internal server error." }, { status: 500 });
  }
}
