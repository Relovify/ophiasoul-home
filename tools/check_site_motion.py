#!/usr/bin/env python3
"""Offline motion contract checks. No browser or network is used."""
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "src/site.css").read_text()
JS = (ROOT / "assets/site.js").read_text()


class Values(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.values = {}
        self.current = None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "dd" and attrs.get("id", "").startswith("r-"):
            self.current = attrs["id"]
            self.values[self.current] = [attrs, ""]

    def handle_data(self, data):
        if self.current:
            self.values[self.current][1] += data

    def handle_endtag(self, tag):
        if tag == "dd":
            self.current = None


class SiteMotionChecks(unittest.TestCase):
    def test_approved_hero_motion_is_unchanged_with_picture(self):
        hero = CSS.split("/* Hero motion", 1)[1].split(".cover-text > h1", 1)[0]
        hero = hero.replace("> picture > img.mark", "> img.mark")
        self.assertEqual(hashlib.sha256(hero.encode()).hexdigest(),
                         "7f9a772d7fcb905b48224b4463762b29d20c8012880cc18c8114ef0417769d51")

    def test_no_js_pages_have_visible_results_and_no_reveal_gate(self):
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for language in ("", "en/"):
                path = ROOT / prefix / language / "caio.html"
                with self.subTest(page=str(path.relative_to(ROOT))):
                    source = path.read_text()
                    self.assertNotIn("js-motion", source)
                    self.assertNotIn("motion-reveal", source)
                    values = Values(source).values
                    self.assertGreater(len(values), 0)
                    for key, (attrs, text) in values.items():
                        self.assertTrue(text.strip(), key)
                        self.assertRegex(text, r"\d", key)
                        self.assertNotIn("hidden", attrs, key)
                        self.assertNotEqual(attrs.get("aria-hidden"), "true", key)

    def test_reveal_gate_reduced_motion_and_print(self):
        motion = CSS.split("/* Site motion:", 1)[1].split("@media (prefers-reduced-motion: reduce)", 1)[0]
        self.assertIn("@media screen and (prefers-reduced-motion: no-preference)", motion)
        for selectors, declarations in re.findall(r"([^{}]+)\{([^{}]+)\}", motion):
            if "motion-reveal" in selectors or "motion-line" in selectors or "motion-divider" in selectors:
                self.assertTrue(all(s.strip().startswith("html.js-motion ") for s in selectors.split(",")))
        reduced = CSS.split("@media (prefers-reduced-motion: reduce)", 1)[1].split("/* ── print", 1)[0]
        reduced_rules = re.findall(r"([^{}]+)\{([^{}]+)\}", reduced)
        for selector in (".motion-reveal", ".motion-line", ".motion-divider::before", ".button-shine::after"):
            declarations = next(body for selectors, body in reduced_rules if selector in selectors)
            self.assertIn("animation: none;", declarations)
            self.assertIn("transition: none;", declarations)
            if selector != ".button-shine::after":
                self.assertIn("opacity: 1;", declarations)
                self.assertIn("transform: none;", declarations)
        self.assertIn("opacity: 1; transform: none; animation: none; transition: none;", reduced)
        self.assertIn("return !!motionQuery && !motionQuery.matches", JS)
        self.assertIn("if (!canMove() || !window.IntersectionObserver)", JS)
        self.assertIn("var canMove = function ()", JS)
        for asset in (CSS, (ROOT / "assets/site.css").read_text(), JS):
            for obsolete in ("finishCounts", "count-value", "count-digits"):
                self.assertNotIn(obsolete, asset)

    def test_new_motion_uses_only_transform_and_opacity(self):
        motion = CSS.split("/* Site motion:", 1)[1].split("@media (prefers-reduced-motion: reduce)", 1)[0]
        frames = motion.split("@keyframes button-glint", 1)[1]
        self.assertEqual(set(re.findall(r"([\w-]+):", frames)), {"transform", "opacity"})
        for transition in re.findall(r"transition:\s*([^;]+);", motion):
            transition = re.sub(r"var\([^)]*\)", "0ms", transition)
            self.assertTrue(all(part.strip().split()[0] in ("transform", "opacity", "none") for part in transition.split(",")))
        self.assertNotIn("infinite", motion)
        arc = re.search(r"\.dial \.arc \{([^}]+)\}", CSS)[1]
        self.assertNotIn("transition", arc)
        self.assertNotIn("stroke-dashoffset", motion)
        self.assertNotIn("box-shadow", motion)
        self.assertNotIn("filter:", motion)
        self.assertIn("background: var(--hairline)", motion)

    def test_glint_has_its_own_clip_and_checks_stay_unpublished(self):
        clip = re.search(r"\.button-shine \{([^}]+)\}", CSS)[1]
        self.assertIn("overflow: hidden", clip)
        self.assertIn("border-radius: inherit", clip)
        self.assertIn("pointer-events: none", clip)
        self.assertIn("rgba(var(--hero-sheen-core), 0.65)", CSS)
        cta = re.search(r"\.cta \{([^}]+)\}", CSS)[1]
        self.assertNotIn("overflow", cta)
        self.assertRegex((ROOT / "_config.yml").read_text(), r"(?m)^  - tools$")


if __name__ == "__main__":
    unittest.main(verbosity=2)
