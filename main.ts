// Hand-in for the 4 December 2026 world-news image (v2).
//
// Checks that entry.png is a real PNG inside the competition limits,
// then copies it into $MAKEFUN_OUTPUT_DIR as entry.png (mode 0644).
// Node 22+, standard library only. No network, no randomness.

import { chmodSync, copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024; // 1 MiB
const MAX_SIDE = 1024; // pixels
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message: string): never {
  console.error(`entry check failed: ${message}`);
  process.exit(1);
}

function pngSize(bytes: Buffer): { width: number; height: number } {
  // A PNG needs at least its 8-byte magic plus the 25-byte IHDR chunk.
  if (bytes.length < 33) fail("entry.png is too short to be a PNG file");
  if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("entry.png does not start with the PNG magic bytes");
  }
  // IHDR stores width and height as big-endian uint32 at offsets 16, 20.
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width === 0 || height === 0) fail("entry.png has a zero dimension");
  if (width > MAX_SIDE || height > MAX_SIDE) {
    fail(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
  }
  return { width, height };
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) fail("MAKEFUN_OUTPUT_DIR is not set");

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");

let png: Buffer;
try {
  png = readFileSync(source);
} catch (error) {
  fail(`cannot read ${source}: ${(error as Error).message}`);
}
if (png.length > MAX_BYTES) {
  fail(`entry.png is ${png.length} bytes, over the 1 MiB limit`);
}
const { width, height } = pngSize(png);

mkdirSync(outDir, { recursive: true });
const target = join(outDir, "entry.png");
copyFileSync(source, target);
chmodSync(target, 0o644);

const copied = statSync(target);
console.log(`ok: entry.png ${width}x${height}, ${copied.size} bytes -> ${target}`);
