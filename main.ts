// main.ts — validate entry.png and copy it into $MAKEFUN_OUTPUT_DIR.
// Node 22+, standard library only. No dependencies, no network.

import { copyFileSync, chmodSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, "entry.png");
const MAX_BYTES = 1024 * 1024; // 1 MiB
const MAX_DIM = 1024;

function fail(message: string): never {
  console.error("main.ts: " + message);
  process.exit(1);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) fail("MAKEFUN_OUTPUT_DIR is not set");

let data: Buffer;
try {
  data = readFileSync(SRC);
} catch {
  fail("cannot read " + SRC);
}

if (data.length > MAX_BYTES) {
  fail(`entry.png is ${data.length} bytes, over the 1 MiB limit`);
}

// PNG signature: 89 50 4E 47 0D 0A 1A 0A
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (data.length < 33 || !data.subarray(0, 8).equals(PNG_MAGIC)) {
  fail("entry.png is not a real PNG file");
}

// IHDR chunk: width and height are big-endian uint32 at offsets 16 and 20.
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width > MAX_DIM || height > MAX_DIM) {
  fail(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
}

mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "entry.png");
copyFileSync(SRC, dest);
chmodSync(dest, 0o644);

const copied = statSync(dest);
console.log(
  `ok: entry.png ${width}x${height}, ${copied.size} bytes -> ${dest}`,
);
