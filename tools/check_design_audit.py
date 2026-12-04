#!/usr/bin/env python3
"""Offline checks for generated metadata, keyboard targets and calculator fallback."""
from html.parser import HTMLParser
from pathlib import Path
import importlib.util
import re
import unittest
from check_scroll_motion import contrast, rules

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
    def test_all_screen_sections_have_the_same_explicit_map_in_every_theme(self):
        for page in build.load_pages(None):
            expected = {
                block["options"].get("id") or f'b{block["number"]}':
                "2" if block["kind"] == "calculator" else "1"
                for block in page["blocks"] if block["kind"] != "footer"
            }
            for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
                with self.subTest(page=prefix + page["meta"]["output"]):
                    parsed = Page((ROOT / (prefix + page["meta"]["output"])).read_text())
                    sections = parsed.elements("section")
                    if page["meta"]["layout"] == "screens":
                        self.assertEqual({s["id"]: s.get("data-screens") for s in sections}, expected)
                    else:
                        self.assertTrue(all("data-screens" not in s for s in sections))

    def test_screen_minima_allow_growth_and_keep_sections_unclipped(self):
        css = (ROOT / "assets/site.css").read_text()
        for selector, body, context in rules(css):
            targets = [s.strip().split()[-1] for s in selector.split(",")]
            if not any(re.search(r"\.slide\b", target) and "::" not in target for target in targets):
                continue
            self.assertNotRegex(body, r"(?m)(?:^|;)\s*height\s*:")
            self.assertNotRegex(body, r"overflow(?:-[xy])?\s*:\s*(?:hidden|clip)")
            if 'data-screens=' in selector:
                self.assertTrue(any("screen" in c and "min-width: 60em" in c and "min-height: 45em" in c for c in context))
                self.assertIn("min-height:", body)

    def test_hero_entrance_is_visible_without_scripts_and_screen_motion_only(self):
        css = (ROOT / "assets/site.css").read_text()
        entrance = re.search(r"@keyframes hero-content-enter\s*\{(.*?)\n  \}", css, re.S)[1]
        self.assertEqual(set(re.findall(r"([\w-]+):", entrance)), {"transform", "opacity"})
        self.assertIn("from { transform: translateY(4px); opacity: 0.92; }", entrance)
        self.assertIn("to { transform: translateY(0); opacity: 1; }", entrance)
        animations = [(selector, body, context) for selector, body, context in rules(css)
                      if "animation:" in body and "hero-content-enter" in body]
        self.assertEqual(len(animations), 1)
        selector, body, context = animations[0]
        self.assertEqual(selector, '[data-layout="screens"] .slide.cover .cover-text')
        self.assertIn("160ms", body)
        self.assertEqual(context, ("@media screen and (prefers-reduced-motion: no-preference)",))
        for selector, body, _ in rules(css):
            if "cover-text" in selector:
                self.assertNotRegex(body, r"(?:opacity|visibility|display)\s*:")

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
        for file, currency, monthly, yearly, saved_hours, technical_hours in (
            ("caio.html", "MXN", "$204,135", "$2,449,624", "1,203", "7,378"),
            ("en/caio.html", "USD", "$31,925", "$383,098", "679", "4,160"),
        ):
            source = (ROOT / file).read_text()
            parsed = Page(source)
            inputs = parsed.elements("input")
            self.assertEqual(len(inputs), 27)
            self.assertTrue(all("disabled" in control for control in inputs))
            self.assertFalse(any(control.get("type") in ("hidden", "number", "tel") for control in inputs))
            self.assertIn(f'data-cur="{currency}"', source)
            self.assertIn(f'id="r-savedValue">{monthly}</dd>', source)
            self.assertIn(f'id="r-annualValue">{yearly}</dd>', source)
            self.assertIn(f'id="r-savedHours">{saved_hours} h</dd>', source)
            self.assertIn(f'id="r-technicalHours">{technical_hours} h</dd>', source)
            self.assertEqual([c["value"] for c in inputs if c.get("type") == "radio" and "checked" in c], ["mid", "24"])
            self.assertEqual(len([c for c in inputs if c.get("role") == "switch" and c.get("aria-checked") == "true"]), 7)
            ranges = [c for c in inputs if c.get("type") == "range"]
            self.assertEqual(len(ranges), 14)
            for control in ranges:
                self.assertIn("hint-" + control["id"].split("-")[1], control["aria-describedby"].split())
                self.assertIn("label-" + control["id"], control["aria-labelledby"].split())
                self.assertTrue(control["aria-valuetext"])
                if "people" in control["id"]:
                    self.assertEqual(control["min"], "0")
                    self.assertEqual(control["step"], "0.5")
                else:
                    self.assertEqual(control["step"], "any")
                    self.assertEqual(control["data-step"], "0.5" if currency == "USD" else "5")
                    self.assertIn("data-cost", control)
            self.assertIn('class="headline-results" aria-live="polite" aria-atomic="true"', source)
            self.assertIn('<dl class="sr-only exact-results">', source)

    def test_every_calculator_control_disables_autocomplete(self):
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for file in ("caio.html", "en/caio.html"):
                with self.subTest(page=prefix + file):
                    source = (ROOT / (prefix + file)).read_text()
                    calculator = source.split('<div class="calc dash sample-calc"', 1)[1].split('<dl class="sr-only exact-results">', 1)[0]
                    parsed = Page(calculator)
                    controls = parsed.elements("input") + parsed.elements("button")
                    self.assertEqual(len(controls), 41)
                    self.assertTrue(all(control.get("autocomplete") == "off" for control in controls))

    def test_calculator_figures_do_not_break_inside_numbers(self):
        css_rules = {selector: body for selector, body, _ in rules((ROOT / "assets/site.css").read_text())}
        for selector in (".headline-stat dd", ".department-readout dd", ".value-bubble output"):
            with self.subTest(selector=selector):
                self.assertRegex(css_rules[selector], r"white-space:\s*nowrap\s*;")
        self.assertIn("flex-wrap: wrap", css_rules[".headline-results"])
        self.assertIn("flex-wrap: wrap", css_rules[".department-readout"])
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for file in ("caio.html", "en/caio.html"):
                source = (ROOT / (prefix + file)).read_text()
                headline = source.split('<dl class="headline-results"', 1)[1].split('</dl>', 1)[0]
                self.assertIn('<div class="headline-stat headline-stat-hero">', headline)
                self.assertEqual(re.findall(r'id="r-([^"]+)"', headline),
                                 ["savedValue", "savedHours", "annualValue"])

    def test_calculator_notes_use_quiet_type_and_cards_do_not_stretch(self):
        css_rules = {selector: body for selector, body, context in rules((ROOT / "assets/site.css").read_text()) if not context}
        note_text = css_rules[".calculator-notes, .calculator-notes p, .calculator-notes li, .calculator-notes a, .calculator-notes details.fold > summary"]
        for declaration in ("font-size: var(--fs-caption)", "font-weight: 400", "color: var(--ink-2-card)",
                            "line-height: var(--lh-read)"):
            self.assertIn(declaration, note_text)
        heading = css_rules["details.calculator-notes-fold > summary"]
        self.assertIn("font-size: var(--fs-label)", heading)
        self.assertIn("font-weight: 400", heading)
        self.assertIn("color: var(--ink-2-card)", heading)
        self.assertIn("align-content: start", css_rules[".department-controls"])
        self.assertIn("align-items: start", css_rules[".department-grid"])
        self.assertIn("grid-auto-rows: max-content", css_rules[".department-grid"])
        for declaration in ("font-size: var(--fs-caption)", "color: var(--ink-2-card)", "white-space: nowrap"):
            self.assertIn(declaration, css_rules[".metric-label"])
        self.assertIn("white-space: nowrap", css_rules[".department-readout dt"])
        self.assertNotIn("display: grid", css_rules[".calculator-notes"])
        for declaration in ("border-top: 1px solid var(--hairline)", "padding-top: 16px"):
            self.assertIn(declaration, css_rules[".calculator-notes"])
        for property_name in ("border-top:", "padding-top:"):
            self.assertNotIn(property_name, css_rules[".starting-figures"])
        for declaration in ("font-size: 0.75rem", "text-align: right", "color: var(--ink-2-card)",
                            "line-height: var(--lh-read)"):
            self.assertIn(declaration, css_rules[".starting-figures"])

    def test_method_diagram_chips_wrap_and_caption_ink_has_aa_contrast(self):
        parsed_rules = list(rules((ROOT / "assets/site.css").read_text()))
        light = next(body for selector, body, context in parsed_rules if selector == ":root" and not context)
        dark = next(body for selector, body, context in parsed_rules
                    if selector.startswith(':root[data-ground="dark"]') and context == ("@media screen",))
        tokens = lambda body: dict(re.findall(r"(--[\w-]+):\s*(#[0-9A-Fa-f]{6})", body))
        for theme in (tokens(light), {**tokens(light), **tokens(dark)}):
            for background in ("--card", "--ground", "--band"):
                self.assertGreaterEqual(contrast(theme["--ink-2-card"], theme[background]), 4.5)
        css_rules = {selector: body for selector, body, context in parsed_rules if not context}
        self.assertIn("display: flex", css_rules[".method-row"])
        self.assertIn("flex-wrap: wrap", css_rules[".method-row"])
        self.assertIn("flex: 0 0 auto", css_rules[".method-step"])
        self.assertIn("white-space: nowrap", css_rules[".method-operator"])
        for selector in (".method-diagram", ".method-row"):
            self.assertIn("min-width: 0", css_rules[selector])

    def test_possible_path_contrast_and_readable_labels(self):
        parsed_rules = list(rules((ROOT / "assets/site.css").read_text()))
        light = next(body for selector, body, context in parsed_rules if selector == ":root" and not context)
        dark = next(body for selector, body, context in parsed_rules
                    if selector.startswith(':root[data-ground="dark"]') and context == ("@media screen",))
        tokens = lambda body: dict(re.findall(r"(--[\w-]+):\s*(#[0-9A-Fa-f]{6})", body))
        css_rules = {selector: body for selector, body, context in parsed_rules if not context}
        ceiling_token = re.search(r"stroke: var\((--[\w-]+)\)", css_rules[".path-ceiling-line"])[1]
        caption_token = re.search(r"color: var\((--[\w-]+)\)", css_rules[".starting-figures"])[1]
        for theme in (tokens(light), {**tokens(light), **tokens(dark)}):
            self.assertGreaterEqual(contrast(theme[ceiling_token], theme["--card"]), 3)
            for background in ("--card", "--ground", "--band"):
                self.assertGreaterEqual(contrast(theme[caption_token], theme[background]), 4.5)
        self.assertIn("width: 100%", css_rules[".path-plot svg"])
        self.assertIn("height: auto", css_rules[".path-plot svg"])
        self.assertIn("12px/14px", css_rules[".path-level"])
        self.assertIn("transform: translateY(calc(-100% - 3px))", css_rules[".path-level"])
        self.assertIn("transform: translateY(3px)", css_rules[".path-level-realistic"])
        self.assertIn("text-align: right", css_rules[".path-level-realistic"])
        self.assertIn("12px/16px", css_rules[".path-ticks"])
        self.assertIn("stroke-width: 2px", css_rules[".path-curve, .path-realistic-line"])
        self.assertIn("stroke-dasharray:", css_rules[".path-realistic-line"])
        self.assertTrue(any(selector == ".path-horizon, .path-marker" and "display: none" in body
                            and context == ("@media print",) for selector, body, context in parsed_rules))

    def test_possible_path_desktop_grid_and_phone_order(self):
        parsed_rules = list(rules((ROOT / "assets/site.css").read_text()))
        base = {selector: body for selector, body, context in parsed_rules if not context}
        desktop = {selector: body for selector, body, context in parsed_rules
                   if context == ("@media screen and (min-width: 960px)",)}
        phone = {selector: body for selector, body, context in parsed_rules
                 if context == ("@media screen and (max-width: 959px)",)}
        self.assertIn("order: 2", base[".calc.dash.sample-calc > .dash-out"])
        self.assertIn("order: 3", base[".possible-path"])
        self.assertIn("order: 4", base[".department-controls"])
        self.assertIn("order: 6", base[".calculator-notes"])
        self.assertIn("margin-top: -12px", phone[".possible-path"])
        self.assertIn("margin-top: -8px", phone[".calculator-notes"])
        for declaration in ("grid-column: 1 / -1", "grid-row: 3",
                            "grid-template-columns: minmax(0, 1fr) minmax(0, 2fr)"):
            self.assertIn(declaration, desktop[".possible-path"])
        for selector, row in ((".possible-path > h3", 1), (".possible-path > .path-caption", 2),
                              (".possible-path > .path-horizon", 3), (".possible-path > .path-readout", 4)):
            self.assertIn("grid-column: 1", desktop[selector])
            self.assertIn(f"grid-row: {row}", desktop[selector])
        self.assertIn("grid-column: 2", desktop[".possible-path > .path-chart"])
        self.assertIn("grid-row: 1 / 5", desktop[".possible-path > .path-chart"])
        self.assertIn("height: 200px", desktop[".possible-path .path-plot"])
        self.assertIn("height: 100%", desktop[".possible-path .path-plot svg"])
        for declaration in ("grid-column: 1", "grid-row: 4"):
            self.assertIn(declaration, desktop[".calculator-notes"])
        for declaration in ("grid-column: 1", "grid-row: 2"):
            self.assertIn(declaration, desktop[".department-controls"])
        for declaration in ("grid-column: 2", "grid-row: 2", "position: sticky",
                            "max-height: calc(100dvh - var(--bar-h) - 32px)", "overflow-y: auto"):
            self.assertIn(declaration, desktop[".calc.dash.sample-calc > .dash-out"])

    def test_footer_keeps_the_complete_legal_name(self):
        for page in build.load_pages(None):
            source = (ROOT / page["meta"]["output"]).read_text()
            self.assertIn('<p class="foot-identity"><span>Ophiasoul</span><span>Oficinas Valle, S.A. de C.V.</span></p>', source)

    def test_calculator_captions_sales_and_source_targets_without_javascript(self):
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for file, anchor, caption, sales in (
                ("caio.html", "fuentes", "Horas de oficina del equipo al mes", "$474 millones"),
                ("en/caio.html", "sources", "Team office hours a month", "$50 million"),
            ):
                with self.subTest(page=prefix + file):
                    source = (ROOT / (prefix + file)).read_text()
                    self.assertIn(caption, source)
                    parsed = Page(source)
                    self.assertEqual(len(parsed.elements("meter")), 1)
                    self.assertIn(sales, source)
                    self.assertEqual(len(re.findall(r'id="share-bar-\d" style="width:[\d.]+%"', source)), 7)
                    self.assertIn(f'href="#{anchor}"', source)
                    self.assertRegex(source, f'<details class="fold" id="{anchor}"><summary>')

    def test_initial_results_match_business_examples_and_zero(self):
        for lang in ("es", "en"):
            dataset = build.load_calculator_data(lang)
            company = dataset["companies"]["mid"]
            totals = build.calculator_totals(company["people"], company["costPerHour"], dataset)
            self.assertAlmostEqual(totals["annualValue"], totals["savedValue"] * 12)
            zero = build.calculator_totals([0] * 7, company["costPerHour"], dataset)
            self.assertTrue(all(zero[key] == 0 for key in ("technicalHours", "technicalValue", "savedHours", "savedValue", "annualValue")))
            self.assertAlmostEqual(totals["rows"][3]["saved"],
                                   company["people"][3] * dataset["hoursPerMonth"] * dataset["departments"][3]["firstYearRate"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
