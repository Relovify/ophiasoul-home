#!/usr/bin/env python3
"""Offline checks for the still hero, image delivery and isolated CTA rim."""
from pathlib import Path
import hashlib
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "src/site.css").read_text()
JS = (ROOT / "src/site.js").read_text()


class HeroMotionChecks(unittest.TestCase):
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
                self.assertNotRegex(page, r"mark-sheen|bezel")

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
                expected_alt = ("[line to approve]" if language == "en" else "Símbolo de Ophiasoul") if file.name == "index.html" and index == 0 else ""
                self.assertEqual(png["alt"], expected_alt)
                if index == 0:
                    self.assertEqual(png.get("fetchpriority"), "high")
                    self.assertNotIn("loading", png)
                else:
                    self.assertNotIn("fetchpriority", png)
                    self.assertEqual(png.get("loading"), "lazy")
                    self.assertEqual(png.get("decoding"), "async")
        self.assertIn(".cover-mark > picture { display: contents; }", CSS)

    def test_still_rays_draw_after_load_at_idle_and_only_resize(self):
        rays = JS.split("  var raysCanvas =", 1)[1].split("  /* 3.", 1)[0]
        self.assertNotRegex(rays, r"requestAnimationFrame|setInterval|performance\.now")
        for required in ("window.requestIdleCallback(initRays", "window.addEventListener('load', idleRays",
                         "small ? 1.5 : 2", "small ? 44 : 72", "layer < 3", "[0.06, 0.085, 0.11]",
                         "window.setTimeout(drawRays, 150)", "window.clearTimeout(resizeTimer)",
                         "querySelectorAll('[data-clear]')", "shadowBlur = 48", "destination-in",
                         "createRadialGradient", "createLinearGradient"):
            self.assertIn(required, rays)
        for prefix in ("", "en/"):
            page = (ROOT / prefix / "index.html").read_text()
            self.assertIn('<canvas class="hero-rays" aria-hidden="true"></canvas>', page)
            self.assertEqual(len(re.findall(r'<(?:p|h1|a) data-clear|<a class="cta hero-cta" data-clear', page)), 4)

    def test_only_hero_rim_animates_and_reduced_motion_is_still(self):
        for retired in ("hero-glyph-float", "hero-metal-pulse", "hero-metal-sweep", "hero-content-enter", "mark-sheen"):
            self.assertNotIn(retired, CSS)
            self.assertNotIn(retired, JS)
        self.assertEqual(set(re.findall(r"@keyframes ([\w-]+)", CSS)), {"hero-rim", "logo-drift"})
        self.assertIn(".hero-cta::before { animation: hero-rim 5s linear infinite; }", CSS)
        self.assertIn(".hero-cta::before { animation: none; transition: none; }", CSS)
        self.assertIn("mask-composite: exclude", CSS)
        self.assertIn("padding: 2px", CSS)
        self.assertIn(".hero-cta .cta-season { z-index: 1; }", CSS)
        self.assertNotIn("overflow", re.search(r"\.cta \{([^}]+)\}", CSS)[1])
        for page in ROOT.rglob("*.html"):
            source = page.read_text()
            self.assertEqual(source.count('class="cta hero-cta"'), 1 if page.name == "index.html" else 0)
        self.assertRegex((ROOT / "_config.yml").read_text(), r"(?m)^  - tools$")


if __name__ == "__main__":
    unittest.main(verbosity=2)
