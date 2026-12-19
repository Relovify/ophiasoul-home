#!/usr/bin/env python3
"""Offline checks for the moving hero, image delivery and isolated CTA rim."""
from pathlib import Path
import hashlib
import json
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.hero_geometry import geometry, serialized_geometry, distance
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "src/site.css").read_text()
JS = (ROOT / "src/site.js").read_text()


class HeroMotionChecks(unittest.TestCase):
    def test_home_symbol_is_a_quick_subtle_shimmer_and_hidden_when_motion_is_off(self):
        # James: "Symbol should appear very fast and subtle, like a shimmer. If motion is off, it should not be seen".
        from tools.check_design_audit import rules
        parsed = list(rules(CSS))
        fixed = [(body, context) for selector, body, context in parsed
                 if selector == '[data-home] .slide.cover .cover-mark:has(> .mark-sheen) > picture > img.mark']
        self.assertEqual(len(fixed), 1)
        body, context = fixed[0]
        self.assertEqual(context, ())
        self.assertIn('opacity: 0', body)
        self.assertIn('animation: none', body)
        self.assertNotRegex(body, r'visibility:|display:|position:|width:|height:')
        sheen = [(body, context) for selector, body, context in parsed
                 if selector == '[data-home] .slide.cover .mark-sheen']
        self.assertEqual(len(sheen), 1)
        self.assertIn('display: block', sheen[0][0])
        self.assertFalse(any('prefers-reduced-motion' in c for c in sheen[0][1]))
        bands = [(body, context) for selector, body, context in parsed
                 if selector == '[data-home] .slide.cover .mark-sheen::after']
        still = next(body for body, context in bands if not any('prefers-reduced-motion' in c for c in context))
        self.assertIn('inset: 0 -100%', still)
        self.assertIn('opacity: 0', still)
        self.assertIn('transform: none', still)
        self.assertNotIn('animation:', still)
        motion = next(body for body, context in bands if any('no-preference' in c for c in context))
        self.assertIn('hero-metal-sweep 7s ease-in-out 0.6s infinite', motion)
        sweep = CSS.split('@keyframes hero-metal-sweep {', 1)[1].split('\n}', 1)[0]
        gone = re.search(r'([\d.]+)%, 100% \{[^}]*opacity: 0;', sweep)
        self.assertIsNotNone(gone)
        self.assertGreaterEqual(7 * (1 - float(gone[1]) / 100), 2)
        frames = sorted((float(percent), float(re.search(r'opacity:\s*([\d.]+)', body)[1]))
                        for selectors, body in re.findall(r'([\d.% ,]+)\{([^}]+)\}', sweep)
                        for percent in re.findall(r'([\d.]+)%', selectors))
        self.assertEqual([p for p, _ in frames], [0, 3, 4, 11, 100])
        self.assertEqual(frames[0][1], 0)
        self.assertEqual(frames[-1][1], 0)
        self.assertGreater(max(o for _, o in frames), 0)
        self.assertLessEqual(max(o for _, o in frames), .45)
        visible = sum(7 * (end - start) / 100
                      for (start, a), (end, b) in zip(frames, frames[1:]) if a > 0 or b > 0)
        self.assertLess(visible, 1)
        self.assertAlmostEqual(visible, .77)
        self.assertAlmostEqual(7 * (frames[1][0] - frames[0][0]) / 100, .2, delta=.03)
        self.assertLessEqual(7 * (frames[2][0] - frames[1][0]) / 100, .1)
        self.assertAlmostEqual(7 * (frames[3][0] - frames[2][0]) / 100, .5, delta=.03)
        paused = next(body for selector, body, context in parsed
                      if selector == '[data-home] .art-paused .mark-sheen::after' and not context)
        self.assertIn('opacity: 0 !important', paused)
        self.assertIn('animation: none !important', paused)
        reduced = next(body for selector, body, context in parsed
                       if '.mark-sheen::after' in selector and
                       context == ('@media (prefers-reduced-motion: reduce)',))
        self.assertIn('animation: none', reduced)

    def test_ratified_mark_and_home_image_geometry(self):
        self.assertEqual(hashlib.sha256((ROOT / "assets/img-1e10bae4b7.png").read_bytes()).hexdigest(),
                         "1e10bae4b76bf64c620b2e76e40cac2999f6767b3a33b4a06189d5f748b39f4f")
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for language in ("", "en/"):
                file = ROOT / prefix / language / "index.html"
                page = file.read_text()
                image = re.search(r'<div class="cover-mark"><picture><source[^>]+>(<img[^>]+>)</picture>', page)[1]
                self.assertNotIn("srcset", image)
                self.assertIn('width="480" height="480"', image)
                self.assertIn('fetchpriority="high"', image)
                stylesheet = re.search(r'<link rel="stylesheet" href="([^"]+)"', page)[1]
                self.assertEqual((file.parent / stylesheet).resolve(), ROOT / "assets/site.css")
                source = re.search(r' src="([^"]+)"', image)[1]
                self.assertEqual((file.parent / source).resolve(), ROOT / "assets/img-1e10bae4b7.png")
                self.assertNotRegex(page, r"bezel")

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
                self.assertEqual((png["width"], png["height"]), ("480", "480"))
                language = re.search(r'<html\b[^>]*lang="([^"]+)"', page)[1]
                expected_alt = ("Ophiasoul symbol" if language == "en" else "Símbolo de Ophiasoul") if file.name == "index.html" and index == 0 else ""
                self.assertEqual(png["alt"], expected_alt)
                if index == 0:
                    self.assertEqual(png.get("fetchpriority"), "high")
                    self.assertNotIn("loading", png)
                else:
                    self.assertNotIn("fetchpriority", png)
                    self.assertEqual(png.get("loading"), "lazy")
                    self.assertEqual(png.get("decoding"), "async")
        self.assertIn(".cover-mark > picture { display: contents; }", CSS)

    def test_rays_restore_depth_and_packets_with_idle_start_and_pausing(self):
        rays = JS.split("  /* The comp's three ray", 1)[1].split("  /* 3.", 1)[0]
        for required in ("window.requestIdleCallback(init", "window.addEventListener('load', later",
                         "small ? 1.5 : 2", "small ? 44 : 72", "L < 3", "[.06, .085, .11]",
                         "t * .006 * (.6 + it.z)", "Math.sin(t * .07)", "t * .045",
                         "1000 / 30", "document.hidden", "vis ? play() : stop()",
                         "window.cancelAnimationFrame(raf)", "draw(still ? 41 : 0)",
                         "if (still || raf || !vis || document.hidden) return",
                         "window.clearTimeout(resizeTimer)", "}, 150)",
                         "querySelectorAll('[data-clear]')", "shadowBlur = 48", "destination-in",
                         "createRadialGradient", "createLinearGradient"):
            self.assertIn(required, rays)
        for prefix in ("", "en/"):
            page = (ROOT / prefix / "index.html").read_text()
            self.assertIn('<canvas class="hero-rays" aria-hidden="true"></canvas>', page)
            # the rays keep clear of the heading, the copy, the booking button and the calculator link under it
            self.assertEqual(len(re.findall(r'<(?:p|h1|a) data-clear|<a class="cta hero-cta" data-clear', page)), 5)
            self.assertEqual(page.count('<p data-clear class="link-line calculator-link">'), 1)

    def test_hero_art_restored_rim_is_seven_seconds_and_reduced_motion_is_still(self):
        # James: "the glow effect around the CTA is too much, it should just be a little light spark along the rim."
        for restored in ("hero-glyph-float", "hero-metal-pulse", "hero-metal-sweep", "mark-sheen"):
            self.assertIn(restored, CSS)
        self.assertNotIn("hero-content-enter", CSS)
        self.assertIn(".hero-cta::before { animation: hero-rim 7s linear infinite; }", CSS)
        self.assertIn(".hero-cta::before { animation: none; transition: none; }", CSS)
        self.assertIn(".rim-paused .hero-cta::before { animation-play-state: paused; }", CSS)
        self.assertRegex(CSS, r"@media \(prefers-reduced-motion: reduce\) \{\s*\.hero-cta::before \{ animation: none; transition: none; \}")
        self.assertIn("--rim-highlight: #FFF6DC", CSS)
        self.assertIn("--rim-tint: #D8C58D", CSS)
        self.assertNotIn("cta-glow", CSS)
        ring = re.search(r"\.hero-cta::before \{([^}]+mask-composite: exclude;[^}]*)\}", CSS)[1]
        for declaration in ("position: absolute", "inset: -2px", "padding: 2px", "border-radius: inherit",
                            "pointer-events: none"):
            self.assertIn(declaration, ring)
        self.assertIn("conic-gradient(from var(--rim-angle), transparent 0deg 336deg, var(--rim-tint) 348deg, var(--rim-highlight) 354deg, transparent 360deg)", ring)
        self.assertNotIn("filter:", ring)
        self.assertNotIn("box-shadow", ring)
        self.assertNotRegex(ring, r"#[0-9a-fA-F]+|rgba?\(|hsla?\(")
        self.assertNotIn("clip-path", ring)
        self.assertNotIn("clip-path: polygon(evenodd", CSS)
        self.assertNotIn(".hero-cta::after", CSS)
        self.assertIn("mask-composite: exclude", CSS)
        self.assertIn("padding: 2px", CSS)
        self.assertNotIn(".hero-cta .cta-season", CSS)
        self.assertNotIn("overflow", re.search(r"\.cta \{([^}]+)\}", CSS)[1])
        for page in ROOT.rglob("*.html"):
            source = page.read_text()
            self.assertEqual(source.count('class="cta hero-cta"'), 1 if page.name == "index.html" else 0)
            self.assertNotIn('class="cta-glow"', source)
            if page.name == "index.html":
                hero = re.search(r'<a\b[^>]*class="cta hero-cta"[^>]*>(.*?)</a>', source, re.S)[1]
                self.assertNotIn('class="cta-season"', hero)
        self.assertRegex((ROOT / "_config.yml").read_text(), r"(?m)^  - tools$")

    def test_matrix_geometry_comes_from_source_with_less_than_one_pixel_error(self):
        data = geometry()
        source = json.loads((ROOT / "content/hero-r71/hero-r71-paths.json").read_text())
        self.assertEqual(data["crop"], [464, 0, 1080, 736])
        self.assertEqual(data["image"], [1200, 1434])
        self.assertLess(len(serialized_geometry().encode()), 20_000)
        self.assertEqual(len(data["arcs"]), 4)
        worst = 0
        for original, simplified in zip(source["arcs"], data["arcs"]):
            points = simplified["pts"]
            self.assertEqual(simplified["closed"], original["closed"])
            for point in original["pts"]:
                worst = max(worst, min(distance(point, a, b) for a, b in zip(points, points[1:])))
        self.assertLess(worst, 1)
        self.assertEqual([a["pts"] for a in data["axes"]], [a["pts"][-2:] for a in source["axes"]])
        self.assertEqual(data["orbit_nodes"], source["orbit_nodes"])
        self.assertEqual(len(data["mechanism_nodes"]), 16)
        names = [name for node in data["mechanism_nodes"] for name in node["names"]]
        self.assertCountEqual(names, [n["name"] for n in source["mechanism_nodes"]])
        for a in source["mechanism_nodes"]:
            for b in source["mechanism_nodes"]:
                if math.dist(a["xy"], b["xy"]) < 14:
                    self.assertTrue(any(a["name"] in n["names"] and b["name"] in n["names"]
                                        for n in data["mechanism_nodes"]))
        for name in data["sequence"]:
            self.assertIn(name, names + [n["name"] for n in data["orbit_nodes"]])
        self.assertIn("hero-r71-paths.json", (ROOT / "tools/hero_geometry.py").read_text())
        self.assertIn("serialized_geometry()", (ROOT / "build.py").read_text())
        built = (ROOT / "assets/site.js").read_text()
        self.assertIn("var matrix = " + serialized_geometry() + ";", built)
        rays = JS.split("  /* The comp's three ray", 1)[1].split("  /* 3.", 1)[0]
        self.assertNotIn("bezierCurveTo", rays)
        self.assertNotIn("var pole", rays)
        self.assertNotIn("sway", rays)

    def test_light_is_masked_by_visible_surface_edges_without_drawn_traces(self):
        # James: "the motion should be like the 3D skeleton structure blender made it from, but for the surface elements only".
        from tools.hero_wire import WIRE_NAME, WIRE_LIMIT, wire_mask
        wire = ROOT / "assets" / WIRE_NAME
        self.assertEqual(wire.read_bytes(), wire_mask())
        self.assertLessEqual(wire.stat().st_size, WIRE_LIMIT)
        field = JS.split("  function fieldLines(t)", 1)[1].split("  function draw(t)", 1)[0]
        self.assertIn("if (still || !matrixBox", field)
        self.assertIn("lightCtx.globalCompositeOperation = 'destination-in'", field)
        self.assertIn("lightCtx.drawImage(wireMask, 0, 0)", field)
        self.assertIn("ctx.drawImage(lights, matrixBox[0], matrixBox[1], w, h)", field)
        self.assertIn("t / 10.5 + .37", field)
        matrix = JS.split("  var matrix = null;", 1)[1].split("  function buildMask()", 1)[0]
        self.assertNotIn("Path2D", matrix)
        blue = JS.split("  function buildWireMask()", 1)[1].split("  function draw(t)", 1)[0]
        for removed in (".stroke(", "strokeSlice", "setLineDash", "lineTo", "getImageData"):
            self.assertNotIn(removed, blue)

    def test_matrix_masks_glows_without_reduced_motion_light_and_shares_the_ray_lifecycle(self):
        result = subprocess.run(["node", "tools/check_hero_matrix.mjs", serialized_geometry()],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
