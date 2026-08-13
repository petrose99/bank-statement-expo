import { NextResponse } from "next/server";
import { auth } from "@/lib/auth";
import { prisma } from "@/lib/db";

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  const session = await auth();
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { id } = await params;

  const conversion = await prisma.conversion.findUnique({
    where: { id, userId: session.user.id },
  });

  if (!conversion) {
    return NextResponse.json({ error: "Not found" }, { status: 404 });
  }

  return NextResponse.json({
    id: conversion.id,
    filename: conversion.filename,
    bank: conversion.bankDetected,
    reconciled: conversion.reconciled,
    warnings: conversion.warnings,
    formats: ["xlsx", "csv", "sage", "xero", "qbo"],
    pages: conversion.pageCount,
    createdAt: conversion.createdAt.toISOString(),
  });
}
