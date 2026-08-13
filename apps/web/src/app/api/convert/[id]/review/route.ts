import { NextResponse } from "next/server";
import { auth } from "@/lib/auth";
import { prisma } from "@/lib/db";
import { exportAfterReview } from "@/lib/parserClient";
import { saveFile } from "@/lib/storage";
import { randomUUID } from "crypto";
import type { ParseResult, Statement } from "@shared/types";

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  const session = await auth();
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { id } = await params;

  const conversion = await prisma.conversion.findFirst({
    where: { id, userId: session.user.id },
    select: {
      id: true,
      filename: true,
      status: true,
      reviewData: true,
      extractionMethod: true,
      overallConfidence: true,
    },
  });

  if (!conversion) {
    return NextResponse.json({ error: "Not found" }, { status: 404 });
  }

  if (conversion.status !== "review") {
    return NextResponse.json({ error: "This conversion is not pending review" }, { status: 400 });
  }

  return NextResponse.json({
    id: conversion.id,
    filename: conversion.filename,
    extractionMethod: conversion.extractionMethod,
    confidence: conversion.overallConfidence,
    reviewData: conversion.reviewData as unknown as ParseResult,
  });
}

export async function POST(
  request: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const session = await auth();
    if (!session?.user?.id) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const { id } = await params;

    const conversion = await prisma.conversion.findFirst({
      where: { id, userId: session.user.id, status: "review" },
    });

    if (!conversion) {
      return NextResponse.json({ error: "Not found or not in review status" }, { status: 404 });
    }

    const body = await request.json();
    const statement = body.statement as Statement;

    if (!statement || !statement.transactions) {
      return NextResponse.json({ error: "Invalid statement data" }, { status: 400 });
    }

    const zipBuffer = await exportAfterReview(statement);
    const resultKey = `${session.user.id}/${randomUUID()}.zip`;
    saveFile(resultKey, zipBuffer);

    const updated = await prisma.conversion.update({
      where: { id },
      data: {
        status: "completed",
        resultKey,
        reconciled: statement.reconciled ?? false,
        bankDetected: statement.bank_id,
        reviewedAt: new Date(),
        reviewData: undefined,
      },
    });

    return NextResponse.json({
      id: updated.id,
      status: "completed",
      bankDetected: updated.bankDetected,
      reconciled: updated.reconciled,
    });
  } catch (err: unknown) {
    const message = err instanceof Error ? err.message : "Review submission failed.";
    return NextResponse.json({ error: message }, { status: 500 });
  }
}
