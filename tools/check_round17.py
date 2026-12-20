#!/usr/bin/env python3
"""Offline contracts for package buttons and calculator readouts."""
from pathlib import Path
import html
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build
from check_scroll_motion import Page, rules


class Round17Checks(unittest.TestCase):
    def surfaces(self, filename):
        for prefix in ("", "preview/light", "preview/dark", "preview/mix"):
            for folder in ("", "en"):
                yield ROOT / prefix / folder / filename

    def test_packages_share_exact_two_line_markup_and_outline_style(self):
        expected = {
            "es": [("Anteproyecto", "$138,750"),
                   ("Dirección Operativa", "$314,500/mes"), ("Cotizar", None)],
            "en": [("AI Operating Blueprint", "USD 7,500"),
                   ("AI Operating Leadership", "USD 17,000/month"), ("Request a quote", None)],
        }
        for filename in ("index.html", "caio.html"):
            for path in self.surfaces(filename):
                page = Page(path.read_text())
                lang = "en" if "en" in path.relative_to(ROOT).parts else "es"
                cards = page.with_class("package-card")
                self.assertEqual(len(cards), 3, path)
                for card, (name, price) in zip(cards, expected[lang]):
                    children = [n for n in page.nodes if card in n["parents"]]
                    button = next(n for n in children if n["tag"] == "a")
                    self.assertEqual(button["attrs"]["class"], "cta cta-outline package-button")
                    names = [n for n in children if n["attrs"].get("class") == "package-button-name"]
                    prices = [n for n in children if n["attrs"].get("class") == "package-button-price"]
                    self.assertEqual([n["text"] for n in names], [name])
                    self.assertEqual([n["text"] for n in prices], [price] if price else [])
                    self.assertEqual(button["text"], name + (" " + price if price else ""))
        css = {s: b for s, b, context in rules((ROOT / "src/site.css").read_text()) if not context}
        self.assertIn("grid-auto-rows: 1fr", css[".package-cards"])
        self.assertIn("margin-top: auto", css[".package-card .action"])
        button = css[".package-card .action > .cta.package-button"]
        for declaration in ("display: flex", "align-items: center", "justify-content: center",
                            "width: 100%", "height: auto", "min-height: 80px", "box-sizing: border-box", "var(--package-accent)"):
            self.assertIn(declaration, button)
        self.assertIn("font-size: 14px", css[".package-button-name"])
        self.assertIn("font-size: 12px", css[".package-button-price"])
        for selector in (".package-button-name", ".package-button-price"):
            # names and prices wrap inside a button that grows from 80 px, never cut
            self.assertIn("white-space: normal", css[selector])
            self.assertNotIn("nowrap", css[selector])
        # the same gold rim on all three buttons; the card tints (10% gold, 14% blue, 10% teal) tell them apart
        for i, (tint, colour) in enumerate((("90%", "#B79A56"), ("86%", "#3F4FF0"), ("90%", "#1F5F5B")), 1):
            self.assertIn("--package-accent: #B79A56", css[f".package-card:nth-child({i})"])
            self.assertIn(f"color-mix(in srgb, var(--card) {tint}, {colour})", css[f".package-card:nth-child({i})"])

    def test_closed_departments_show_the_open_monthly_value_without_dots(self):
        for path in self.surfaces("caio.html"):
            page = Page(path.read_text())
            cards = page.with_class("department-card")
            self.assertEqual(len(cards), 7, path)
            for i, card in enumerate(cards):
                self.assertEqual(card["tag"], "details")
                self.assertNotIn("open", card["attrs"])
                summary = next(n for n in page.nodes if n["tag"] == "summary" and n["parents"] and n["parents"][-1] is card)
                self.assertNotIn("·", summary["text"])
                inside = [n for n in page.nodes if summary in n["parents"]]
                value = next(n for n in inside if n["attrs"].get("id") == f"summary-money-{i}")
                row = next(n for n in page.nodes if n["attrs"].get("id") == f"row-money-{i}")
                self.assertEqual(value["text"], row["text"])
                self.assertEqual([n["attrs"]["id"] for n in inside if n["attrs"].get("id", "").startswith("summary-bar-")], [f"summary-bar-{i}"])
                self.assertFalse(any("department-summary" in n["attrs"].get("class", "").split() for n in page.nodes))
        script = (ROOT / "src/site.js").read_text()
        self.assertNotIn("put('department-summary-'", script)
        self.assertIn("put('summary-money-' + i, moneyText(row.savedValue));", script)

    def test_path_readout_is_gone_from_page_script_and_styles(self):
        for path in self.surfaces("caio.html"):
            page = Page(path.read_text())
            self.assertFalse(any(n["attrs"].get("id", "").startswith("path-") for n in page.nodes), path)
            self.assertFalse(any("path-readout" in n["attrs"].get("class", "") for n in page.nodes), path)
        css = {s: b for s, b, context in rules((ROOT / "src/site.css").read_text()) if not context}
        self.assertFalse(any("path-readout" in selector for selector in css))
        self.assertNotIn("path-readout", (ROOT / "src/site.js").read_text())

    def test_market_note_stays_inside_calculator_with_caption_style(self):
        for path in self.surfaces("caio.html"):
            page = Page(path.read_text())
            notes = page.with_class("calculator-market")
            self.assertEqual(len(notes), 1)
            self.assertTrue(any("sample-calc" in n["attrs"].get("class", "").split() for n in notes[0]["parents"]))
            self.assertTrue(any("calc-size" in n["attrs"].get("class", "").split() for n in notes[0]["parents"]))
            self.assertEqual(notes[0]["text"],
                             "This example uses U.S. data and U.S. dollars. Switching language changes the market and resets the example."
                             if "en" in path.relative_to(ROOT).parts else
                             "Este ejemplo usa datos de México y pesos mexicanos. Al cambiar de idioma cambia el mercado y el ejemplo vuelve a empezar.")
        css = {s: b for s, b, context in rules((ROOT / "src/site.css").read_text()) if not context}
        for declaration in ("font-size: var(--fs-caption)", "color: var(--ink-2-card)", "line-height: var(--lh-read)", "max-width: var(--measure)"):
            self.assertIn(declaration, css[".calculator-market"])

    def test_company_sizes_faq_is_exact_and_no_built_page_says_not_specified(self):
        # the sizes answer is a short list, one size and its range a row; every figure stays as it was
        expected = {
            "en": [("Small business", "10–50 people"), ("Middle market", "USD 5M–100M annual revenue"), ("Enterprise", "over USD 100M")],
            "es": [("Pequeña", "MXN 4–95 M"), ("Mediana", "MXN 95–1,900 M"), ("Grande", "más de MXN 1,900 M")],
        }
        for lang, rows in expected.items():
            self.assertEqual(build.company_size_rows(lang), rows)
        for path in self.surfaces("index.html"):
            lang = "en" if "en" in path.relative_to(ROOT).parts else "es"
            page = Page(path.read_text())
            faq = next(n for n in page.nodes if n["attrs"].get("id") == "preguntas")
            sizes = [n for n in page.nodes if n["tag"] == "dl" and faq in n["parents"] and "company-sizes" in n["attrs"].get("class", "").split()]
            self.assertEqual(len(sizes), 1, path)
            terms = [n["text"] for n in page.nodes if n["tag"] == "dt" and sizes[0] in n["parents"]]
            values = [n["text"] for n in page.nodes if n["tag"] == "dd" and sizes[0] in n["parents"]]
            self.assertEqual(list(zip(terms, values)), expected[lang], path)
            lead = [n["text"] for n in page.nodes if n["tag"] == "p" and faq in n["parents"]]
            self.assertEqual("Ventas anuales:" in lead, lang == "es", path)
        # one column of rows on every screen: the tablet rule that splits a plain pair list must not split this one
        css = {selector: body for selector, body, context in rules((ROOT / "src/site.css").read_text()) if not context}
        self.assertIn("grid-template-columns: minmax(0, 1fr)", css["dl.pairs.company-sizes"])
        for path in build.built_html_paths(build.load_pages(None)):
            self.assertNotIn("not specified", html.unescape(path.read_text()).lower(), path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
