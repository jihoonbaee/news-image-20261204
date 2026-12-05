#!/usr/bin/env node
'use strict';

// Copy the finished entry into the judge's output directory and surface any
// gate-limit problems on stderr. Standard library only, no build step.

const fs = require('node:fs');
const path = require('node:path');

const MAX_BYTES = 1048576;
const MAX_DIM = 1024;
const PNG_SIG = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

function jpegSize(buf) {
  let i = 2;
  while (i + 9 < buf.length) {
    if (buf[i] !== 0xff) return { w: 0, h: 0 };
    let marker = buf[i + 1];
    while (marker === 0xff) { i += 1; marker = buf[i + 1]; }
    i += 2;
    if (marker === 0xd8 || marker === 0xd9) continue;
    if (i + 2 > buf.length) break;
    const len = buf.readUInt16BE(i);
    if (len < 2) break;
    const isSof = marker >= 0xc0 && marker <= 0xcf &&
      marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
    if (isSof && i + 7 < buf.length) {
      return { h: buf.readUInt16BE(i + 3), w: buf.readUInt16BE(i + 5) };
    }
    i += len;
  }
  return { w: 0, h: 0 };
}

function readKindAndSize(buf) {
  if (buf.length >= 24 && buf.subarray(0, 8).equals(PNG_SIG) &&
      buf.toString('ascii', 12, 16) === 'IHDR') {
    return { kind: 'png', w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
  }
  if (buf.length >= 4 && buf[0] === 0xff && buf[1] === 0xd8) {
    const { w, h } = jpegSize(buf);
    return { kind: 'jpeg', w, h };
  }
  return { kind: 'unknown', w: 0, h: 0 };
}

const source = path.resolve(process.cwd(), 'entry.png');
if (!fs.existsSync(source)) {
  console.error(`ERROR: cannot find ${source}`);
  process.exit(1);
}

const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = path.join(outputDir, 'entry.png');
const bytes = fs.readFileSync(source);
fs.mkdirSync(outputDir, { recursive: true });
fs.writeFileSync(target, bytes);

const { kind, w, h } = readKindAndSize(bytes);
const warnings = [];
if (bytes.length > MAX_BYTES) {
  warnings.push(`file is ${bytes.length} bytes, over the ${MAX_BYTES}-byte limit`);
}
if (kind === 'unknown') {
  warnings.push('file is neither a valid PNG nor a JPEG');
}
if ((w > MAX_DIM || h > MAX_DIM) && kind !== 'unknown') {
  warnings.push(`dimensions ${w}x${h} exceed ${MAX_DIM}x${MAX_DIM}`);
}
if (kind === 'jpeg' && (w === 0 || h === 0)) {
  warnings.push('could not read JPEG dimensions');
}

for (const warning of warnings) console.error('WARNING: ' + warning);
console.log(`copied ${source} -> ${target} (${bytes.length} bytes, ${kind} ${w}x${h})`);
