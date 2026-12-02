#!/usr/bin/env python3
"""Make the hero shine mask from the original glyph; standard library only.

    python3 tools/make_hero_mask.py

Keep the source grid unchanged. Alpha below 128 becomes 0; the rest becomes 255.
Only the shine uses this file. The visible image keeps the original artwork.
"""
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "assets/img-1e10bae4b7.png"
OUTPUT = ROOT / "assets/hero-metal-mask.png"


def hard_mask(data):
    """Convert a non-interlaced, 8-bit RGBA PNG to a white binary alpha mask."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    packed = bytearray()
    offset = 8
    while offset < len(data):
        length, kind = struct.unpack_from(">I4s", data, offset)
        payload = data[offset + 8:offset + 8 + length]
        if kind == b"IHDR":
            width, height, depth, colour, compression, filtering, interlace = struct.unpack(">IIBBBBB", payload)
            assert (depth, colour, compression, filtering, interlace) == (8, 6, 0, 0, 0)
        elif kind == b"IDAT":
            packed.extend(payload)
        offset += length + 12

    raw = zlib.decompress(packed)
    stride = width * 4
    assert len(raw) == height * (stride + 1)
    previous = bytearray(stride)
    scanlines = bytearray()
    opaque = 0
    for y in range(height):
        start = y * (stride + 1)
        mode = raw[start]
        assert 0 <= mode <= 4
        row = bytearray(raw[start + 1:start + stride + 1])
        for x in range(stride):
            left = row[x - 4] if x >= 4 else 0
            up = previous[x]
            corner = previous[x - 4] if x >= 4 else 0
            estimate = left + up - corner
            paeth = min((left, up, corner), key=lambda value: abs(estimate - value))
            predictor = (0, left, up, (left + up) // 2, paeth)[mode]
            row[x] = (row[x] + predictor) & 255
        scanlines.append(0)  # PNG filter: none
        for alpha in row[3::4]:
            solid = alpha >= 128
            opaque += solid
            scanlines.extend((255, 255, 255, 255 if solid else 0))
        previous = row

    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload)))

    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (data[:8] + chunk(b"IHDR", header)
           + chunk(b"IDAT", zlib.compress(scanlines, 9)) + chunk(b"IEND", b""))
    return png, width, height, opaque


def main():
    png, width, height, opaque = hard_mask(SOURCE.read_bytes())
    OUTPUT.write_bytes(png)
    print(f"Wrote {OUTPUT.relative_to(ROOT)}; source and mask: {width} x {height}.")
    print(f"Alpha counts: 0 = {width * height - opaque}; 255 = {opaque}; other = 0.")


if __name__ == "__main__":
    main()
