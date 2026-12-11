#!/usr/bin/env python3
"""Offline contracts for the request and floating document surfaces."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build


class Round16Checks(unittest.TestCase):
    def test_privacy_addresses_are_exact_in_source_and_all_outputs(self):
        for lang, content, output, address, forbidden in (
            ("es", "aviso-de-privacidad.md", "aviso-de-privacidad.html", "privacidad@ophiasoul.ai", "privacy@ophiasoul.ai"),
            ("en", "en/aviso-de-privacidad.md", "en/privacy-notice.html", "privacy@ophiasoul.ai", "privacidad@ophiasoul.ai"),
        ):
            for path in [ROOT / "content" / content, *[ROOT / prefix / output for prefix in ("", "preview/light", "preview/dark", "preview/mix")]]:
                source = path.read_text()
                with self.subTest(page=str(path.relative_to(ROOT)), lang=lang):
                    self.assertEqual(source.count(address), 8)
                    self.assertEqual(source.count("mailto:" + address), 4)
                    self.assertNotIn(forbidden, source)

    def test_documents_reuse_cards_without_changing_copy(self):
        outputs = {"aviso-de-privacidad.html", "en/privacy-notice.html", "condiciones.html", "en/conditions.html",
                   "explicacion-consultoria.html", "en/how-we-work.html"}
        for page in build.load_pages(None):
            if page["meta"]["output"] not in outputs:
                continue
            for prefix in ("", "preview/light", "preview/dark", "preview/mix"):
                source = (ROOT / prefix / page["meta"]["output"]).read_text()
                sections = re.findall(r'<section class="slide [^>]+>(.*?)</section>', source, re.S)
                self.assertEqual(len(sections), len(page["blocks"]) - 1)
                self.assertIn('document-cover', source)
                self.assertEqual(source.count('middle-band document-band'), len(sections) - 1)
                self.assertEqual(source.count('class="wrap stack float-card"'), len(sections) - 1)
                if page["meta"]["output"] in ("condiciones.html", "en/conditions.html"):
                    self.assertEqual(source.count('class="conditions-note"'), 3)

    def test_request_layout_keeps_controls_and_accessibility_hooks(self):
        for name in ("solicitud.html", "en/request.html"):
            source = (ROOT / name).read_text()
            self.assertTrue(re.search(r'<html\b[^>]* data-request>', source), name + ': request surface hook')
            self.assertEqual(source.count('<section class="step float-card"'), 11)
            self.assertTrue('class="intake-shell middle-band"' in source, name + ': shared middle band')
            self.assertEqual(source.count('class="intake-art" aria-hidden="true"'), 1)
            for hook in ('class="hero-rays"', 'class="art-gears"', 'class="art-r71"', 'class="memory"',
                         'class="count" aria-live="polite"', 'id="main-content" tabindex="-1"',
                         'id="done-sent"', 'id="done-mail"', 'id="fallback-text"'):
                self.assertTrue(hook in source, name + ': missing ' + hook)
            self.assertFalse('.intake-panel.end{--ground:#0B0B17' in source, name + ': obsolete dark theme')
        css = (ROOT / "src/site.css").read_text()
        self.assertIn('[data-request] .intake-art { position: absolute; inset: 0; overflow: hidden; z-index: 0; pointer-events: none; opacity: .18;', css)
        self.assertIn('-webkit-mask: url(hero-r71-wire.png) right top / contain no-repeat; mask: url(hero-r71-wire.png) right top / contain no-repeat;', css)
        self.assertIn('.document-band .conditions-note { margin-top: 24px; font-size: var(--fs-caption); color: var(--ink-2-card); }', css)


if __name__ == "__main__":
    unittest.main(verbosity=2)
