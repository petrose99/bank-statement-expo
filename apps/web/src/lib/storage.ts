import { existsSync, mkdirSync, writeFileSync, readFileSync, unlinkSync } from "fs";
import { join, dirname } from "path";

const STORAGE_DIR = process.env.STORAGE_DIR || join(process.cwd(), ".storage");

export function saveFile(key: string, data: Buffer): string {
  const path = join(STORAGE_DIR, key);
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, data);
  return path;
}

export function readFile(key: string): Buffer | null {
  const path = join(STORAGE_DIR, key);
  if (!existsSync(path)) return null;
  return readFileSync(path);
}

export function deleteFile(key: string): void {
  const path = join(STORAGE_DIR, key);
  if (existsSync(path)) unlinkSync(path);
}
