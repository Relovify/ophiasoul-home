#!/usr/bin/env python3
"""Offline checks for generated metadata, keyboard targets and calculator fallback."""
from html.parser import HTMLParser
from pathlib import Path
import importlib.util
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("site_build", ROOT / "build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.nodes = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.nodes.append((tag, dict(attrs)))

    def elements(self, tag):
        return [attrs for name, attrs in self.nodes if name == tag]


class DesignAuditChecks(unittest.TestCase):
    def test_all_generated_pages_keep_indexing_and_localized_metadata(self):
        pages = build.load_pages(None)
        count = 0
        for page in pages:
            output = page["meta"]["output"]
            for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
                with self.subTest(page=prefix + output):
                    parsed = Page((ROOT / (prefix + output)).read_text())
                    meta = {m.get("name", m.get("property")): m.get("content") for m in parsed.elements("meta")}
                    self.assertEqual(meta.get("robots"), None if not prefix and output in build.INDEXED else "noindex")
                    self.assertEqual(meta["og:locale"], "es_MX" if page["meta"]["lang"] == "es" else "en_US")
                    self.assertEqual(meta["og:title"], page["meta"]["title"])
                    self.assertTrue(meta["description"])
                    self.assertEqual(meta["description"], meta["og:description"])
                    if page["meta"].get("description"):
                        self.assertEqual(meta["description"], page["meta"]["description"])
                    else:
                        hero = next(it["text"] for b in page["blocks"] for it in b["items"] if it["type"] == "title")
                        self.assertEqual(meta["description"], build.plain(hero))
                    self.assertTrue(meta["og:image"].startswith(build.SITE_URL))
                    count += 1
        self.assertEqual(count, 40)

    def test_skip_link_precedes_header_and_targets_focusable_main(self):
        for page in build.load_pages(None):
            source = (ROOT / page["meta"]["output"]).read_text()
            parsed = Page(source)
            self.assertEqual(parsed.elements("a")[0]["href"], "#main-content")
            self.assertEqual(parsed.elements("main"), [{"id": "main-content", "tabindex": "-1"}])
            self.assertLess(source.index('class="skip-link"'), source.index('<header'))
            self.assertIn("Skip to main content" if page["meta"]["lang"] == "en" else "Saltar al contenido principal", source)
            self.assertNotIn('<script>document.documentElement.classList.add', source)

    def test_calculator_starts_read_only_with_real_results(self):
        for file, symbol in (("caio.html", "$"), ("en/caio.html", "MX$")):
            source = (ROOT / file).read_text()
            parsed = Page(source)
            inputs = parsed.elements("input")
            self.assertEqual(len(inputs), 16)
            self.assertTrue(all("disabled" in control for control in inputs))
            self.assertIn(f'id="r-mes">{symbol}35,700</span>', source)
            self.assertIn(f'id="r-anio">{symbol}428,600</span>', source)
            self.assertIn('id="r-horas">192 h</span>', source)
            self.assertIn('id="r-horasanio">2,304 h</span>', source)
            self.assertIn('stroke-dasharray="20.00 100"', source)
            self.assertIn('stroke-dasharray="25.00 100"', source)
            self.assertIn('class="calc-edit-hint" hidden', source)
            for control in inputs:
                if control.get("type") == "number":
                    self.assertIn("required", control)
                    self.assertIn("e-" + control["id"], control["aria-describedby"].split())
            for field in ("parte", "evitados"):
                for prefix in ("s-", "f-"):
                    control = next(c for c in inputs if c.get("id") == prefix + field)
                    self.assertEqual((control["min"], control["max"]), ("0", "100"))

    def test_footer_keeps_the_complete_legal_name(self):
        for page in build.load_pages(None):
            source = (ROOT / page["meta"]["output"]).read_text()
            self.assertIn('<p class="foot-identity"><span>Ophiasoul</span><span>Oficinas Valle, S.A. de C.V.</span></p>', source)

    def test_initial_results_match_business_examples_and_zero(self):
        values = {"personas": 30, "horas": 8, "costo": 160, "parte": 20,
                  "errores": 40, "costoerror": 500, "evitados": 25}
        fields = lambda: [{"id": key, "value": str(value)} for key, value in values.items()]
        initial = build.calculator_initial(fields(), "MXN", "es", "de", "{n}")
        self.assertEqual((initial["valor"], initial["errores"], initial["semanas"]), ("$30,700", "$5,000", "58"))
        values["costo"], values["costoerror"] = 8, 25
        usd = build.calculator_initial(fields(), "USD", "en", "of", "{n}")
        self.assertEqual((usd["mes"], usd["anio"]), ("$1,800", "$21,400"))
        values["parte"] = values["evitados"] = 0
        zero = build.calculator_initial(fields(), "USD", "en", "of", "{n}")
        self.assertEqual((zero["mes"], zero["horas"], zero["share-a"], zero["share-b"]), ("$0", "0 h", 0, 0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
