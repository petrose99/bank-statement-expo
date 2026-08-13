import { NextResponse } from "next/server";
import { cleanupExpiredConversions } from "@/lib/cleanup";

export async function POST(request: Request) {
  const authHeader = request.headers.get("authorization");
  if (authHeader !== `Bearer ${process.env.PARSER_API_KEY}`) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const deleted = await cleanupExpiredConversions();
  return NextResponse.json({ deleted });
}
