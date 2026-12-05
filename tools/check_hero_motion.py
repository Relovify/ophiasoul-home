#!/usr/bin/env python3
"""Offline hero checks. Pixel calculations do not replace browser screenshots."""
from pathlib import Path
from collections import Counter
import re
import struct
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "src/site.css").read_text()
TIMES = (0.5, 1.5, 2.5, 3.5, 4.5, 5.5)


def png_pixels(path):
    """Decode the shipped non-interlaced RGBA PNG with the standard library."""
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    offset, packed = 8, bytearray()
    while offset < len(data):
        size, kind = struct.unpack_from(">I4s", data, offset)
        chunk = data[offset + 8:offset + 8 + size]
        if kind == b"IHDR":
            width, height, depth, colour, compression, filtering, interlace = struct.unpack(">IIBBBBB", chunk)
            assert (depth, colour, compression, filtering, interlace) == (8, 6, 0, 0, 0)
        elif kind == b"IDAT":
            packed.extend(chunk)
        offset += size + 12
    raw = zlib.decompress(packed)
    stride = width * 4
    assert len(raw) == height * (stride + 1)
    previous, pixels = bytearray(stride), []
    for y in range(height):
        start = y * (stride + 1)
        mode, row = raw[start], bytearray(raw[start + 1:start + stride + 1])
        for x in range(stride):
            left = row[x - 4] if x >= 4 else 0
            up, corner = previous[x], previous[x - 4] if x >= 4 else 0
            estimate = left + up - corner
            distances = (abs(estimate - left), abs(estimate - up), abs(estimate - corner))
            paeth = (left, up, corner)[distances.index(min(distances))]
            predictor = (0, left, up, (left + up) // 2, paeth)[mode]
            row[x] = (row[x] + predictor) % 256
        pixels.extend(tuple(row[x:x + 4]) for x in range(0, stride, 4))
        previous = row
    return pixels


def ease(progress):
    """CSS ease-in-out: cubic-bezier(0.42, 0, 0.58, 1)."""
    low, high = 0.0, 1.0
    for _ in range(50):
        t = (low + high) / 2
        x = 3 * (1 - t) ** 2 * t * 0.42 + 3 * (1 - t) * t ** 2 * 0.58 + t ** 3
        if x < progress:
            low = t
        else:
            high = t
    return 3 * (1 - t) * t ** 2 + t ** 3


def sample(name, prop, seconds):
    animation = re.search(r"animation: " + name + r" ([\d.]+)s ease-in-out(?: ([\d.]+)s)? infinite( alternate)?;", CSS)
    assert animation, name
    duration, delay = float(animation[1]), float(animation[2] or 0)
    elapsed = max(0, seconds - delay)
    progress = (elapsed % duration) / duration * 100
    if animation[3] and int(elapsed / duration) % 2:
        progress = 100 - progress
    body = re.search(r"@keyframes " + name + r" \{(.*?)\n\}", CSS, re.S)[1]
    stops = {}
    for positions, declarations in re.findall(r"([\d%.,\s]+)\{([^}]+)\}", body):
        value = re.search(r"\b" + prop + r": ([^;]+);", declarations)
        if value:
            numbers = tuple(map(float, re.findall(r"-?\d+(?:\.\d+)?", value[1])))
            for position in re.findall(r"[\d.]+(?=%)", positions):
                stops[float(position)] = numbers
    ordered = sorted(stops)
    for start, end in zip(ordered, ordered[1:]):
        if start <= progress <= end:
            fraction = ease((progress - start) / (end - start))
            return tuple(a + (b - a) * fraction for a, b in zip(stops[start], stops[end]))
    raise AssertionError((name, prop, progress))


def metal_delta(pixels, brightness, saturation, band=None):
    """Mean RGB difference without float; the band model uses opaque metal only."""
    total, count = 0.0, 0
    for i, (r, g, b, alpha) in enumerate(pixels):
        if not alpha or (band and alpha != 255):
            continue
        rgb = [min(255, channel * brightness) for channel in (r, g, b)]
        luminance = sum(c * weight for c, weight in zip(rgb, (0.213, 0.715, 0.072)))
        filtered = [max(0, min(255, luminance + saturation * (c - luminance))) for c in rgb]
        if band:
            shift, opacity, stops, blend = band
            x = (i % 480 + 0.5) / 480 * 100 - shift
            for (start, a), (end, b_rgba) in zip(stops, stops[1:]):
                if start <= x <= end:
                    fraction = (x - start) / (end - start)
                    colour = [a[j] + (b_rgba[j] - a[j]) * fraction for j in range(4)]
                    amount = colour[3] * opacity
                    for channel, base in enumerate(filtered):
                        base, light = base / 255, colour[channel] / 255
                        if blend == "multiply":
                            mixed = base * light
                        elif light <= 0.5:
                            mixed = base - (1 - 2 * light) * base * (1 - base)
                        else:
                            curve = ((16 * base - 12) * base + 4) * base if base <= 0.25 else base ** 0.5
                            mixed = base + (2 * light - 1) * (curve - base)
                        filtered[channel] = 255 * (base + (mixed - base) * amount)
                    break
        total += sum(abs(a - b) for a, b in zip(filtered, (r, g, b))) / 3 * alpha / 255
        count += 1
    return total / count


def sheen(ground):
    variant = 0 if ground == "light" else 1
    stops = []
    for role, alpha, position in re.findall(r"rgba\(var\(--hero-sheen-(\w+)\), ([\d.]+)\) ([\d.]+)%", CSS):
        rgb = re.findall(r"--hero-sheen-" + role + r": ([\d, ]+);", CSS)[variant]
        stops.append((float(position), (*map(float, rgb.split(",")), float(alpha))))
    blend = re.findall(r"--hero-sheen-blend: ([\w-]+);", CSS)[variant]
    assert blend in ("multiply", "soft-light")
    assert len(stops) == 8
    return stops, blend


class HeroMotionChecks(unittest.TestCase):
    def test_original_image_and_hard_mask_align_on_all_home_pages(self):
        mask = re.search(r"(?<!-)mask-image: url\(([\w-]+\.png)\);", CSS)[1]
        self.assertNotEqual(mask, "img-1e10bae4b7.png")
        self.assertIn(f"-webkit-mask-image: url({mask});", CSS)
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for language in ("", "en/"):
                file = ROOT / prefix / language / "index.html"
                page = file.read_text()
                stylesheet = re.search(r'<link rel="stylesheet" href="([^"]+)"', page)[1]
                self.assertEqual((file.parent / stylesheet).resolve(), ROOT / "assets/site.css")
                self.assertNotIn(mask, page)
                image = re.search(r'<div class="cover-mark"><picture><source[^>]+>(<img[^>]+>)</picture><span class="mark mark-sheen"', page)[1]
                source = re.search(r' src="([^"]+)"', image)[1]
                self.assertEqual((file.parent / source).resolve(), ROOT / "assets/img-1e10bae4b7.png")
                self.assertNotIn("srcset", image)
                self.assertIn('width="480" height="480"', image)
        for prefix in ("", "-webkit-"):
            for prop, value in (("size", "contain"), ("position", "center"), ("repeat", "no-repeat")):
                self.assertIn(f"{prefix}mask-{prop}: {value};", CSS)
        self.assertIn("mask-mode: alpha;", CSS)
        self.assertIn("object-fit: contain; object-position: center;", CSS)

    def test_mark_pictures_keep_png_fallbacks_and_prioritize_only_the_hero(self):
        for file in ROOT.rglob("*.html"):
            page = file.read_text()
            marks = re.findall(r'<div class="cover-mark"><picture>(<source[^>]+>)(<img[^>]+>)</picture>', page)
            self.assertEqual(len(marks), page.count('<div class="cover-mark">'), str(file))
            for index, (source, image) in enumerate(marks):
                webp = dict(re.findall(r'([\w-]+)="([^"]*)"', source))
                png = dict(re.findall(r'([\w-]+)="([^"]*)"', image))
                self.assertEqual(webp["type"], "image/webp")
                self.assertEqual(webp["srcset"], png.get("srcset", png["src"]).replace(".png", ".webp"))
                self.assertEqual(webp.get("sizes"), png.get("sizes"))
                for candidate in webp["srcset"].split(","):
                    self.assertTrue((file.parent / candidate.strip().split()[0]).is_file())
                self.assertEqual((png["width"], png["height"], png["alt"]), ("480", "480", ""))
                if index == 0:
                    self.assertEqual(png.get("fetchpriority"), "high")
                    self.assertNotIn("loading", png)
                else:
                    self.assertNotIn("fetchpriority", png)
                    self.assertEqual(png.get("loading"), "lazy")
                    self.assertEqual(png.get("decoding"), "async")
        self.assertIn(".cover-mark > picture { display: contents; }", CSS)

    def test_mask_has_only_thresholded_alpha_on_the_original_pixel_grid(self):
        source = ROOT / "assets/img-1e10bae4b7.png"
        mask = ROOT / "assets" / re.search(r"(?<!-)mask-image: url\(([\w-]+\.png)\);", CSS)[1]
        source_size = struct.unpack_from(">II", source.read_bytes(), 16)
        mask_size = struct.unpack_from(">II", mask.read_bytes(), 16)
        self.assertEqual(source_size, (480, 480))
        self.assertEqual(mask_size, source_size)
        original = png_pixels(source)
        alpha = [pixel[3] for pixel in png_pixels(mask)]
        self.assertEqual(alpha, [255 if pixel[3] >= 128 else 0 for pixel in original])
        counts = Counter(alpha)
        self.assertEqual(set(counts), {0, 255})
        print(f"\nMask and source: {mask_size[0]} x {mask_size[1]}; alpha counts: {dict(sorted(counts.items()))}; other = 0.")

    def test_hero_has_no_ground_layer_and_only_allowed_animation_properties(self):
        hero = CSS.split("/* Hero motion", 1)[1].split(".cover-text > h1", 1)[0]
        self.assertNotIn("hero-gold-glow", CSS)
        self.assertNotIn("--hero-glow", CSS)
        for effect in ("drop-shadow", "radial-gradient", "box-shadow", "blur("):
            self.assertNotIn(effect, hero)
        self.assertIn('.slide.cover .cover-mark:has(> .mark-sheen)::before { content: none; }', hero)
        self.assertNotIn('cover-mark:has(> .mark-sheen)::after', CSS)
        self.assertRegex(hero, r'> img\.mark \{\s*object-fit: contain; object-position: center; filter: brightness\(1\) saturate\(1\);')
        for body in re.findall(r"@keyframes hero-[\w-]+ \{(.*?)\n\}", hero, re.S):
            self.assertLessEqual(set(re.findall(r"([\w-]+):", body)), {"filter", "opacity", "transform"})

    def test_reduced_motion_is_still_and_checks_are_not_published(self):
        reduced = CSS.split("@media (prefers-reduced-motion: reduce) {", 1)[1].split("/* ── print", 1)[0]
        self.assertIn("animation: none; transition: none;", reduced)
        self.assertIn(".slide.cover .mark-sheen { display: none; }", reduced)
        self.assertIn(".slide.cover .cover-mark:has(> .mark-sheen) { transform: none; }", reduced)
        self.assertIn("> picture > img.mark { filter: brightness(1) saturate(1); }", reduced)
        self.assertRegex((ROOT / "_config.yml").read_text(), r"(?m)^  - tools$")

    def test_pulse_changes_metal_at_four_required_samples(self):
        pixels = png_pixels(ROOT / "assets/img-1e10bae4b7.png")
        passing = 0
        combined = {ground: 0 for ground in ("light", "dark/mix")}
        print("\nOffline model only: mean RGB levels out of 255; no browser screenshots.")
        print("time  brightness saturation float_px band_x_% band_opacity pulse_mean light_mean dark_mean")
        for seconds in TIMES:
            brightness, saturation = sample("hero-metal-pulse", "filter", seconds)
            delta = metal_delta(pixels, brightness, saturation)
            passing += delta >= 12
            dy, = sample("hero-glyph-float", "transform", seconds)
            dx, = sample("hero-metal-sweep", "transform", seconds)
            opacity, = sample("hero-metal-sweep", "opacity", seconds)
            means = []
            for ground in combined:
                mean = metal_delta(pixels, brightness, saturation, (dx, opacity, *sheen(ground)))
                combined[ground] += mean >= 12
                means.append(mean)
            print(f"{seconds:.1f}   {brightness:.4f}     {saturation:.4f}     {dy:.3f}   {dx:.3f}   {opacity:.3f}        {delta:.3f}     {means[0]:.3f}     {means[1]:.3f}")
        self.assertGreaterEqual(passing, 4)
        for ground, count in combined.items():
            self.assertGreaterEqual(count, 4, ground)
        self.assertEqual(sample("hero-metal-pulse", "filter", 0), (1, 1))
        self.assertAlmostEqual(sample("hero-glyph-float", "transform", 0)[0], 0)
        self.assertAlmostEqual(sample("hero-metal-sweep", "opacity", 0)[0], 0)
        print(f"PASS: pulse alone exceeds 12/255 at {passing}/6 samples.")
        print(f"PASS: pulse with shine exceeds 12/255 at {combined} samples.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
