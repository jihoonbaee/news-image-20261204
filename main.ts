// Copy the rendered news image into the make.fun output directory and
// report any hard gate limit the file misses. Standard library only.
const fs = require("node:fs");
const path = require("node:path");
const process = require("node:process");

const BYTE_LIMIT = 1048576;
const SIDE_LIMIT = 1024;

const src = path.join(__dirname, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const dst = path.join(outDir, "entry.png");

fs.mkdirSync(outDir, { recursive: true });
fs.copyFileSync(src, dst);

function note(message) {
  process.stderr.write("WARNING: " + message + "\n");
}

function jpegSize(buf) {
  let i = 2;
  while (i + 9 < buf.length) {
    if (buf[i] !== 0xff) {
      i += 1;
      continue;
    }
    let marker = buf[i + 1];
    while (marker === 0xff) {
      i += 1;
      marker = buf[i + 1];
    }
    if (marker === 0xd8 || marker === 0xd9 || (marker >= 0xd0 && marker <= 0xd7)) {
      i += 2;
      continue;
    }
    const length = buf.readUInt16BE(i + 2);
    const isFrame = marker >= 0xc0 && marker <= 0xcf &&
      marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
    if (isFrame) {
      return [buf.readUInt16BE(i + 7), buf.readUInt16BE(i + 5)];
    }
    i += 2 + length;
  }
  return [null, null];
}

const bytes = fs.readFileSync(dst);
const size = bytes.length;

if (size > BYTE_LIMIT) {
  note(`entry.png is ${size} bytes; the limit is ${BYTE_LIMIT}.`);
}

let format = "unknown";
let width = null;
let height = null;

const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const isPng = bytes.length >= 24 && pngMagic.every((b, i) => bytes[i] === b);
const isJpeg = bytes.length >= 4 && bytes[0] === 0xff && bytes[1] === 0xd8 &&
  bytes[2] === 0xff;

if (isPng) {
  format = "PNG";
  width = bytes.readUInt32BE(16);
  height = bytes.readUInt32BE(20);
} else if (isJpeg) {
  format = "JPEG";
  const dimensions = jpegSize(bytes);
  width = dimensions[0];
  height = dimensions[1];
}

if (format === "unknown") {
  note("entry.png is not a PNG or JPEG file.");
}

if (width === null || height === null) {
  note("entry.png dimensions could not be read.");
} else if (width > SIDE_LIMIT || height > SIDE_LIMIT) {
  note(`entry.png is ${width}x${height}; the side limit is ${SIDE_LIMIT}px.`);
}
