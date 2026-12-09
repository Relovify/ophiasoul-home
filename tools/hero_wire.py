"""Crop the Freestyle alpha into a lossless white mask, with no image dependency."""
from pathlib import Path
import struct
import zlib

from tools.hero_geometry import crop_box

ROOT = Path(__file__).resolve().parents[1]
WIRE_NAME = "hero-r71-wire.png"
WIRE_LIMIT = 90_000


def wire_mask():
    data = (ROOT / "content/hero-r71/hero-r71-wire.png").read_bytes()
    width, height, depth, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", data[16:29])
    if (depth, color, compression, filtering, interlace) != (8, 6, 0, 0, 0):
        raise ValueError("Wire source must be an 8-bit RGBA PNG")
    packed, pos = bytearray(), 8
    while pos < len(data):
        size = struct.unpack_from(">I", data, pos)[0]
        if data[pos + 4:pos + 8] == b"IDAT":
            packed.extend(data[pos + 8:pos + 8 + size])
        pos += size + 12
    raw = zlib.decompress(packed)
    left, top, right, bottom = crop_box()
    stride = width * 4
    previous, scanlines = bytearray(stride), bytearray()
    for y in range(height):
        start = y * (stride + 1)
        mode, row = raw[start], bytearray(raw[start + 1:start + stride + 1])
        for x in range(stride):
            a = row[x - 4] if x >= 4 else 0
            b, c = previous[x], previous[x - 4] if x >= 4 else 0
            estimate = a + b - c
            paeth = min((a, b, c), key=lambda value: abs(estimate - value))
            row[x] = (row[x] + (0, a, b, (a + b) // 2, paeth)[mode]) & 255
        if top <= y < bottom:
            scanlines.append(0)
            scanlines.extend(row[left * 4 + 3:right * 4:4])
        previous = row

    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload)))

    # Every palette entry is white. Its index preserves the source alpha exactly.
    header = struct.pack(">IIBBBBB", right - left, bottom - top, 8, 3, 0, 0, 0)
    result = (data[:8] + chunk(b"IHDR", header) + chunk(b"PLTE", b"\xff" * 768)
              + chunk(b"tRNS", bytes(range(256))) + chunk(b"IDAT", zlib.compress(scanlines, 9))
              + chunk(b"IEND", b""))
    if len(result) > WIRE_LIMIT:
        raise ValueError(f"Wire mask exceeds {WIRE_LIMIT:,} bytes: {len(result):,}")
    return result
