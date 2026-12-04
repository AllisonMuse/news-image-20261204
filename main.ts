// Entry point for the 4 December 2026 world-news image.
//
// Makes sure entry.png is a real PNG inside the competition limits, then
// drops a copy into the directory named by MAKEFUN_OUTPUT_DIR.
// Node 22 or newer, standard library only — no dependencies, no network.

import * as fs from "node:fs";
import * as path from "node:path";
import { fileURLToPath } from "node:url";

const BYTES_PER_MIB = 1024 * 1024;
const MAX_FILE_BYTES = BYTES_PER_MIB;
const MAX_SIDE_PIXELS = 1024;
// A PNG always starts with these eight bytes.
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
// The shortest file that can still carry a full IHDR chunk.
const IHDR_MIN_LENGTH = 33;

function abort(reason: string): never {
  console.error(`entry check failed: ${reason}`);
  const code = 1;
  process.exit(code);
}

function scriptDir(): string {
  return path.dirname(fileURLToPath(import.meta.url));
}

// Check the PNG signature and read the dimensions out of the IHDR chunk
// (width and height are big-endian uint32 values at offsets 16 and 20).
function readPngDimensions(bytes: Buffer): { width: number; height: number } {
  if (bytes.length < IHDR_MIN_LENGTH) {
    abort("entry.png is too short to be a PNG file");
  }
  for (let i = 0; i < PNG_SIGNATURE.length; i++) {
    if (bytes[i] !== PNG_SIGNATURE[i]) {
      abort("entry.png does not start with the PNG signature");
    }
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width > MAX_SIDE_PIXELS || height > MAX_SIDE_PIXELS) {
    abort(
      `entry.png is ${width} by ${height} pixels, over the 1024x1024 limit`,
    );
  }
  return { width, height };
}

const targetDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!targetDir) {
  abort("MAKEFUN_OUTPUT_DIR is not set");
}

const sourcePath = path.join(scriptDir(), "entry.png");
let png: Buffer;
try {
  png = fs.readFileSync(sourcePath);
} catch (err) {
  abort(`cannot read ${sourcePath}: ${(err as Error).message}`);
}

if (png.length > MAX_FILE_BYTES) {
  abort(`entry.png is ${png.length} bytes, over the 1 MiB limit`);
}

const { width, height } = readPngDimensions(png);

fs.mkdirSync(targetDir, { recursive: true });
const targetPath = path.join(targetDir, "entry.png");
fs.copyFileSync(sourcePath, targetPath);
fs.chmodSync(targetPath, 0o644);

const written = fs.statSync(targetPath);
console.log(
  `ok: entry.png ${width}x${height}, ${written.size} bytes -> ${targetPath}`,
);
