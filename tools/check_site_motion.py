#!/usr/bin/env python3
"""Offline motion contract checks. No browser or network is used."""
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
    def test_reduced_motion_disables_visible_header_transition(self):
        reduced = re.search(
            r"@media \(prefers-reduced-motion: reduce\) \{((?:[^{}]|\{[^{}]*\})*)\}", CSS
        )[1]
        self.assertRegex(
            reduced,
            r"\.js\.header-ready\.bar-on \.bar\s*(?:,[^{}]*)?\{[^{}]*\btransition:\s*none\s*;",
        )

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

    def test_removed_motion_has_no_dead_controllers_or_styles(self):
        for asset in (CSS, (ROOT / "assets/site.css").read_text(), JS):
            for token in ("hero-content-enter", "motion-reveal", "motion-line", "motion-divider", "button-shine",
                          "motion-shining", "offer-pulse", "section-tone", "section-tabs",
                          "finishCounts", "count-value", "count-digits", "band-ground", "band-edge"):
                self.assertNotIn(token, asset)
        arc = re.search(r"\.dial \.arc \{([^}]+)\}", CSS)[1]
        self.assertNotIn("transition", arc)
        self.assertRegex((ROOT / "_config.yml").read_text(), r"(?m)^  - tools$")

    def test_art_and_functional_sequences_restore_only_requested_motion(self):
        names = set(re.findall(r"animation:\s*([\w-]+)", CSS))
        self.assertEqual(names - {"none"}, {"logo-drift", "hero-rim", "hero-glyph-float", "hero-metal-pulse", "hero-metal-sweep",
                                             "gear-turn", "memory-float", "memory-breathe", "hours-return", "process-run",
                                             "approval-arrive", "record-write", "capability-select", "icon-draw",
                                             "icon-sweep", "icon-fan", "icon-drip", "icon-lift", "icon-blink",
                                             "icon-close", "icon-light", "icon-flicker", "icon-tip", "icon-tick",
                                             "icon-confirm", "icon-stamp"})
        reduced = CSS.split("@media (prefers-reduced-motion: reduce) {", 2)[-1]
        for selector in (".cover-mark", ".mark-sheen::after", ".art-gears::before", ".ml-faint",
                         ".ml-bright", ".outcome-icon *", ".tag .capability-icon"):
            self.assertIn(selector, reduced)
        self.assertIn("animation: none; transition: none", reduced)
        self.assertIn(".logo-paused .logo-scroll", CSS)
        self.assertIn("toggle.setAttribute('aria-pressed', String(paused))", JS)
        self.assertIn("strip.classList.toggle('logo-paused', paused)", JS)
        self.assertIn(".logo-ready .logo-toggle { display: none; }", CSS)
        # James: "it should just be a little light spark along the rim."
        self.assertIn(".hero-cta::before { animation: none; transition: none; }", CSS)
        self.assertNotIn("cta-glow", CSS)
        self.assertNotIn("clip-path: polygon(evenodd", CSS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
