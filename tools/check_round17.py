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

    def test_collapsed_areas_use_the_open_readout_structure_without_dots(self):
        for path in self.surfaces("caio.html"):
            page = Page(path.read_text())
            summaries = page.with_class("department-summary")
            self.assertEqual(len(summaries), 7, path)
            for i, summary in enumerate(summaries):
                self.assertEqual(summary["tag"], "dl")
                self.assertEqual(summary["attrs"]["class"], "department-readout department-summary")
                self.assertIn("hidden", summary["attrs"])
                self.assertNotIn("·", summary["text"])
                children = [n for n in page.nodes if summary in n["parents"]]
                labels = [n for n in children if n["tag"] == "dt"]
                values = [n for n in children if n["tag"] == "dd"]
                self.assertEqual(len(labels), 3)
                self.assertEqual([n["attrs"]["id"] for n in values],
                                 [f"summary-{field}-{i}" for field in ("repetitive", "saved", "money")])
                for label, value, field in zip(labels, values, ("repetitive", "saved", "money")):
                    row = next(n for n in page.nodes if n["attrs"].get("id") == f"row-{field}-{i}")
                    self.assertEqual(value["text"], row["text"])
                    self.assertIs(label["parents"][-1], value["parents"][-1])
                    self.assertLess(page.nodes.index(label), page.nodes.index(value))
        script = (ROOT / "src/site.js").read_text()
        self.assertNotIn("put('department-summary-'", script)

    def test_path_readout_has_three_labelled_figures_without_dots(self):
        for path in self.surfaces("caio.html"):
            page = Page(path.read_text())
            readout = next(n for n in page.nodes if n["attrs"].get("id") == "path-readout")
            lang = "en" if "en" in path.relative_to(ROOT).parts else "es"
            data = build.load_calculator_data(lang)
            children = [n for n in page.nodes if readout in n["parents"]]
            self.assertNotIn("·", readout["text"])
            self.assertEqual([n["text"] for n in children if n["tag"] == "dt"],
                             [data[key] for key in ("pathMonthLabel", "pathHoursLabel", "pathValueLabel")])
            values = [n for n in children if n["tag"] == "dd"]
            self.assertEqual([n["attrs"]["id"] for n in values],
                             ["path-readout-month", "path-readout-hours", "path-readout-value"])
            self.assertEqual(values[0]["text"], "12")
            self.assertEqual([n["text"] for n in children if n["attrs"].get("class") == "path-readout-title"],
                             ["Illustrative capacity value" if lang == "en" else "Valor ilustrativo de capacidad"])
        css = {s: b for s, b, context in rules((ROOT / "src/site.css").read_text()) if not context}
        self.assertIn("text-align: center", css[".path-readout"])
        self.assertIn("background: var(--card)", css[".path-readout"])
        self.assertIn("justify-content: center", css[".path-readout-items"])
        self.assertIn("flex-wrap: wrap", css[".path-readout-items"])

    def test_market_note_stays_inside_calculator_with_centred_caption_style(self):
        for path in self.surfaces("caio.html"):
            page = Page(path.read_text())
            notes = page.with_class("calculator-market")
            self.assertEqual(len(notes), 1)
            self.assertTrue(any("sample-calc" in n["attrs"].get("class", "").split() for n in notes[0]["parents"]))
            self.assertEqual(notes[0]["text"],
                             "U.S. model, in USD. Switching language changes the market and resets the example."
                             if "en" in path.relative_to(ROOT).parts else
                             "Modelo de México, en MXN. Cambiar de idioma cambia el mercado y reinicia el ejemplo.")
        css = {s: b for s, b, context in rules((ROOT / "src/site.css").read_text()) if not context}
        for declaration in ("text-align: center", "font-size: var(--fs-caption)", "color: var(--ink-2-card)", "padding: 16px 24px"):
            self.assertIn(declaration, css[".calculator-market"])

    def test_english_faq_is_exact_and_no_built_page_says_not_specified(self):
        expected = "Small business: 10–50 people · Middle market: USD 5M–100M annual revenue · Enterprise: over USD 100M."
        self.assertEqual(build.company_sizes("en"), expected)
        for path in self.surfaces("index.html"):
            if "en" not in path.relative_to(ROOT).parts:
                continue
            page = Page(path.read_text())
            faq = next(n for n in page.nodes if n["attrs"].get("id") == "preguntas")
            self.assertIn(expected, [n["text"] for n in page.nodes if n["tag"] == "p" and faq in n["parents"]])
        for path in build.built_html_paths(build.load_pages(None)):
            self.assertNotIn("not specified", html.unescape(path.read_text()).lower(), path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
