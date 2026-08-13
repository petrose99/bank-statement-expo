import { NextResponse } from "next/server";
import { auth } from "@/lib/auth";
import { prisma } from "@/lib/db";
import { readFile } from "@/lib/storage";

export async function GET(
  request: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const session = await auth();
    if (!session?.user?.id) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const { id } = await params;

    const conversion = await prisma.conversion.findUnique({ where: { id } });
    if (!conversion || conversion.userId !== session.user.id) {
      return NextResponse.json({ error: "Not found" }, { status: 404 });
    }

    if (!conversion.resultKey) {
      return NextResponse.json({ error: "File not found." }, { status: 410 });
    }
    const data = readFile(conversion.resultKey);
    if (!data) {
      return NextResponse.json({ error: "File not found. It may have been auto-deleted." }, { status: 410 });
    }

    return new Response(new Uint8Array(data), {
      headers: {
        "Content-Type": "application/zip",
        "Content-Disposition": `attachment; filename="${conversion.filename.replace(".pdf", "")}-converted.zip"`,
      },
    });
  } catch {
    return NextResponse.json({ error: "Internal server error." }, { status: 500 });
  }
}
