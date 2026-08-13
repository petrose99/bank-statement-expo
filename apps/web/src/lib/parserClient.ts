import type { ParseResult, Statement } from "@shared/types";

const PARSER_URL = process.env.PARSER_API_URL || "http://localhost:8000";
const API_KEY = process.env.PARSER_API_KEY || "";

export async function detectBank(file: Buffer, filename: string, password?: string) {
  const form = new FormData();
  form.append("file", new Blob([new Uint8Array(file)]), filename);
  if (password) form.append("password", password);

  const res = await fetch(`${PARSER_URL}/detect`, {
    method: "POST",
    headers: { "x-api-key": API_KEY },
    body: form,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Parser error" }));
    throw new Error(err.detail || "Detection failed");
  }

  return res.json() as Promise<{ bank_id: string; confidence: number; pages: number }>;
}

export async function parseStatement(
  file: Buffer,
  filename: string,
  formats: string[] = ["xlsx", "csv"],
  password?: string
) {
  const form = new FormData();
  form.append("file", new Blob([new Uint8Array(file)]), filename);
  form.append("formats", formats.join(","));
  if (password) form.append("password", password);

  const res = await fetch(`${PARSER_URL}/parse`, {
    method: "POST",
    headers: { "x-api-key": API_KEY },
    body: form,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Parser error" }));
    throw new Error(err.detail || "Parse failed");
  }

  const metaHeader = res.headers.get("x-statement-meta");
  const zipBuffer = Buffer.from(await res.arrayBuffer());

  let meta = null;
  if (metaHeader) {
    const decoded = Buffer.from(metaHeader, "base64").toString("utf-8");
    meta = JSON.parse(decoded);
  }

  return { zip: zipBuffer, meta };
}

export async function parseForReview(
  file: Buffer,
  filename: string,
  password?: string
): Promise<ParseResult> {
  const form = new FormData();
  form.append("file", new Blob([new Uint8Array(file)]), filename);
  if (password) form.append("password", password);

  const res = await fetch(`${PARSER_URL}/parse-with-review`, {
    method: "POST",
    headers: { "x-api-key": API_KEY },
    body: form,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Parser error" }));
    throw new Error(err.detail || "Parse failed");
  }

  return res.json() as Promise<ParseResult>;
}

export async function exportAfterReview(
  statement: Statement,
  formats: string[] = ["xlsx", "csv", "sage", "xero", "quickbooks"]
): Promise<Buffer> {
  const res = await fetch(`${PARSER_URL}/export?formats=${formats.join(",")}`, {
    method: "POST",
    headers: {
      "x-api-key": API_KEY,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ statement }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Export failed" }));
    throw new Error(err.detail || "Export failed");
  }

  return Buffer.from(await res.arrayBuffer());
}
