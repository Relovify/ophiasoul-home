"""Build the hero's small, source-derived motion geometry without image dependencies."""
import json
import math
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
SEQUENCE = [
    "Orbit dot 1",
    "r38 r16 cross hub disc",
    "r47 satellite pinion hub",
    "r38 r17 lower right wheel raised boss (spoked gear hub)",
    "r38 lower right bearing block",
    "Orbit dot 2",
]


def crop_box():
    """Recover round 1's alpha bounds plus ceil(4%) on each axis, clipped to the render."""
    data = (ROOT / "content/hero-r71/hero-r71-rgba.png").read_bytes()
    w, h, depth, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", data[16:29])
    assert (depth, color, compression, filtering, interlace) == (8, 6, 0, 0, 0)
    pos, chunks = 8, []
    while pos < len(data):
        size = struct.unpack(">I", data[pos:pos + 4])[0]
        if data[pos + 4:pos + 8] == b"IDAT":
            chunks.append(data[pos + 8:pos + 8 + size])
        pos += size + 12
    raw = zlib.decompress(b"".join(chunks))
    previous, bounds = bytearray(w * 4), [w, h, 0, 0]
    for y in range(h):
        start = y * (w * 4 + 1)
        kind, row = raw[start], bytearray(raw[start + 1:start + 1 + w * 4])
        for i in range(w * 4):
            a = row[i - 4] if i >= 4 else 0
            b, c = previous[i], previous[i - 4] if i >= 4 else 0
            p = a + b - c
            distances = (abs(p - a), abs(p - b), abs(p - c))
            paeth = (a, b, c)[distances.index(min(distances))]
            row[i] = (row[i] + (0, a, b, (a + b) // 2, paeth)[kind]) & 255
        xs = [x for x in range(w) if row[x * 4 + 3]]
        if xs:
            bounds = [min(bounds[0], xs[0]), min(bounds[1], y), max(bounds[2], xs[-1] + 1), y + 1]
        previous = row
    px = math.ceil((bounds[2] - bounds[0]) * .04)
    py = math.ceil((bounds[3] - bounds[1]) * .04)
    return [max(0, bounds[0] - px), max(0, bounds[1] - py),
            min(w, bounds[2] + px), min(h, bounds[3] + py)]


def distance(point, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / (dx * dx + dy * dy))) if dx or dy else 0
    return math.hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dy)


def simplify(points, tolerance=.65):
    if len(points) < 3:
        return points
    error, index = max((distance(p, points[0], points[-1]), i) for i, p in enumerate(points[1:-1], 1))
    if error <= tolerance:
        return [points[0], points[-1]]
    return simplify(points[:index + 1], tolerance)[:-1] + simplify(points[index:], tolerance)


def geometry():
    source = json.loads((ROOT / "content/hero-r71/hero-r71-paths.json").read_text())
    # Merge connected components, so the result does not depend on export order.
    groups = []
    for node in source["mechanism_nodes"]:
        touching = [g for g in groups if any(math.dist(node["xy"], p["xy"]) < 14 for p in g)]
        merged = [node]
        for group in touching:
            merged += group
            groups.remove(group)
        groups.append(merged)
    nodes = []
    for group in groups:
        anchor = next((p for p in group if p["name"] in SEQUENCE), None)
        xy = anchor["xy"] if anchor else [round(sum(p["xy"][i] for p in group) / len(group), 3) for i in (0, 1)]
        nodes.append({"names": [p["name"] for p in group], "xy": xy})
    # VP8X stores the actual delivered image size, including resize rounding.
    webp = (ROOT / "assets/hero-r71.webp").read_bytes()
    assert webp[12:16] == b"VP8X"
    image = [1 + int.from_bytes(webp[24:27], "little"), 1 + int.from_bytes(webp[27:30], "little")]
    return {"crop": crop_box(), "image": image,
            "arcs": [{"pts": simplify(a["pts"]), "closed": a["closed"]} for a in source["arcs"]],
            # The last two exported points are each axis's centre-line endpoints.
            "axes": [{"pts": a["pts"][-2:], "closed": False} for a in source["axes"]],
            "orbit_nodes": source["orbit_nodes"], "mechanism_nodes": nodes, "sequence": SEQUENCE}


def serialized_geometry():
    result = json.dumps(geometry(), separators=(",", ":"), ensure_ascii=True)
    if len(result.encode()) >= 20_000:
        raise ValueError("Hero motion geometry must stay below 20,000 bytes")
    return result
