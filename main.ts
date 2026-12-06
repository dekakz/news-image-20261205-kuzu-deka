// news-image-20261205 v1 — "The World in One Day" (Saturday 5 December 2026).
// The front page is drawn by render.py into entry.png beside this file; this
// program copies that image to the grader's output directory. Node 22,
// standard library only, no network, no clock: the same input always yields
// the same bytes.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const HERE = new URL('.', import.meta.url).pathname;
const SOURCE = join(HERE, 'entry.png');
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const DEST = join(OUT_DIR, 'entry.png');

if (!existsSync(SOURCE)) {
  console.error(`main.ts: entry.png is missing next to ${HERE}`);
  process.exit(1);
}

// The gate refuses a picture past 1 MiB or 1024x1024; report it here first so
// a local run shows the problem before the entry is submitted.
const problems = gateProblems(SOURCE);
if (problems.length > 0) {
  for (const p of problems) console.error(`main.ts: ${p}`);
  process.exit(1);
}

copyFileSync(SOURCE, DEST);
const head = readFileSync(SOURCE).subarray(0, 32);
console.log(
  `main.ts: copied entry.png (${statSync(SOURCE).size} bytes, ` +
    `${head.readUInt32BE(16)}x${head.readUInt32BE(20)}) to ${DEST}`,
);

/** Every gate limit the picture at `file` breaks, as plain strings. */
function gateProblems(file: string): string[] {
  const found: string[] = [];
  const bytes = statSync(file).size;
  if (bytes > 1048576) found.push(`entry.png is ${bytes} bytes, over the 1 MiB cap`);
  const head = readFileSync(file).subarray(0, 32);
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = pngSig.every((v, i) => head[i] === v);
  if (!isPng) {
    found.push('entry.png is not a PNG');
  } else {
    const width = head.readUInt32BE(16);
    const height = head.readUInt32BE(20);
    if (width > 1024 || height > 1024) {
      found.push(`entry.png is ${width}x${height}, over the 1024x1024 cap`);
    }
  }
  return found;
}
