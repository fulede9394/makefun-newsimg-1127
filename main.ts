// Front-page entry for Friday, 27 November 2026 (Node 22, stdlib only).
//
// The finished picture is a shipped asset: entry.png lives beside this file,
// and this program's only job is to deliver that exact file to the grader's
// output directory. It draws nothing and re-encodes nothing at run time, so
// two runs can never disagree. Before and after the copy it checks the bytes
// twice — the PNG signature, the size ceiling and the pixel ceiling — and it
// refuses to finish quietly if any check fails.
//
// Locally there is no /output, so aim at a scratch folder instead:
//   MAKEFUN_OUTPUT_DIR=out node main.ts
// The grader runs with /output as the default.

import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

// One place for every limit the bounty sets on the delivered picture.
const SPEC = Object.freeze({
  fileName: "entry.png",
  maxBytes: 1024 * 1024,
  maxSide: 1024,
});

// The eight bytes a PNG must open with. Anything else is not a PNG at all.
const PNG_MAGIC = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function locateFiles() {
  const here = dirname(fileURLToPath(import.meta.url));
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  return {
    from: resolve(here, SPEC.fileName),
    to: resolve(outDir, SPEC.fileName),
    outDir,
  };
}

function digest(payload) {
  return createHash("sha256").update(payload).digest("hex");
}

function assertPng(payload) {
  if (payload.length < PNG_MAGIC.length) {
    throw new Error(`${SPEC.fileName} is shorter than a PNG signature`);
  }
  if (!payload.subarray(0, PNG_MAGIC.length).equals(PNG_MAGIC)) {
    throw new Error(`${SPEC.fileName} does not start with the PNG signature`);
  }
}

function assertWithinLimits(payload) {
  if (payload.length === 0) {
    throw new Error(`${SPEC.fileName} is empty`);
  }
  if (payload.length > SPEC.maxBytes) {
    throw new Error(
      `${SPEC.fileName} is ${payload.length} bytes, above the ` +
        `${SPEC.maxBytes}-byte ceiling`,
    );
  }
}

function assertPixelCeiling(payload) {
  // A PNG header is 8 signature bytes, then a 4-byte length and a 4-byte
  // type ("IHDR"), then width and height as big-endian 32-bit integers at
  // offsets 16 and 20.
  if (payload.length < 24) {
    throw new Error(`${SPEC.fileName} is too short to carry a PNG header`);
  }
  const width = payload.readUInt32BE(16);
  const height = payload.readUInt32BE(20);
  if (width > SPEC.maxSide || height > SPEC.maxSide) {
    throw new Error(
      `${SPEC.fileName} is ${width}x${height}, above the ` +
        `${SPEC.maxSide}x${SPEC.maxSide} ceiling`,
    );
  }
  return { width, height };
}

function assertCompletePng(payload) {
  // A whole PNG ends with the 12-byte IEND trailer; a truncated file
  // would pass the header checks above but fail the gate.
  const IEND = Buffer.from([
    0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
  ]);
  if (!payload.subarray(-IEND.length).equals(IEND)) {
    throw new Error(`${SPEC.fileName} is missing its IEND trailer`);
  }
}

function validate(payload) {
  assertPng(payload);
  assertWithinLimits(payload);
  assertCompletePng(payload);
  return assertPixelCeiling(payload);
}

async function deliver() {
  const { from, to, outDir } = locateFiles();
  const payload = await readFile(from);
  const size = validate(payload);
  await mkdir(outDir, { recursive: true });
  await writeFile(to, payload);
  const written = await readFile(to);
  if (!written.equals(payload)) {
    throw new Error(`${SPEC.fileName} changed while being copied`);
  }
  const sum = digest(written);
  console.log(
    `delivered ${SPEC.fileName} ${size.width}x${size.height} ` +
      `${written.length} bytes sha256=${sum}`,
  );
}

await deliver();
