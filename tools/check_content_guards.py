#!/usr/bin/env python3
"""Offline fixtures for unfinished HTML copy and numeric translation parity."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build


class ContentGuardChecks(unittest.TestCase):
    def test_voice_refuses_listed_words_except_on_allowed_pages(self):
        words = build.voice_words()
        self.assertTrue(any(word == "usted" for word, _, _ in words))
        self.assertTrue(build.check_voice("x.html", "<p>Le pedimos a usted que espere.</p>", words))
        self.assertTrue(build.check_voice("x.html", '<img alt="Built on HighLevel">', words))
        self.assertEqual(build.check_voice("x.html", "<p>Hola a ustedes.</p>", words), [])
        self.assertTrue(build.check_voice("x.html", "<p>Una consultoría trabaja desde fuera.</p>", words))
        self.assertEqual(build.check_voice("explicacion-consultoria.html", "<p>Una consultoría trabaja desde fuera.</p>", words), [])
        self.assertEqual(build.check_voice("x.html", '<a href="explicacion-consultoria">Cómo trabajamos</a>', words), [])

    def test_greeting_stands_alone(self):
        words = build.voice_words()
        for ok in ("<p>Hola, Manuel:</p><p>Soy Jaime.</p>", "<p>Hi Joe,</p><p>I run Ophiasoul.</p>", "<p>Hola:</p>"):
            self.assertEqual(build.check_voice("x.html", ok, words), [], ok)
        for bad in ("<p>Hola, Manuel. Soy Jaime y dirijo Ophiasoul.</p>", "<p>Hi Joe. I run Ophiasoul.</p>"):
            self.assertTrue(build.check_voice("x.html", bad, words), bad)

    def test_headings_go_in_order(self):
        words = build.voice_words()
        self.assertEqual(build.check_voice("x.html", "<h1>a</h1><h2>b</h2><h3>c</h3><h2>d</h2>", words), [])
        self.assertTrue(build.check_voice("x.html", "<h1>a</h1><h3>c</h3>", words))
        self.assertTrue(build.check_voice("x.html", "<h1>a</h1><h1>b</h1>", words))

    def test_standalone_page_may_not_set_its_own_heading_sizes_or_gaps(self):
        page = '<html lang="es" data-standalone><head><style>h2{font-size:40px;color:red}</style><style id="type-system">x</style></head></html>'
        errors = build.check_standalone_type("solicitud.html", page)
        self.assertTrue(any("font-size" in error for error in errors))
        clean = page.replace("font-size:40px;", "")
        self.assertEqual(build.check_standalone_type("solicitud.html", clean), [])
        self.assertTrue(build.check_standalone_type("solicitud.html", clean.replace(" data-standalone", "")))

    def test_html_guard_checks_text_attributes_entities_and_all_marker_forms(self):
        fixture = build.ROOT / "fixture.html"
        for marker in ("[line to approve]", "[heading to approve]", "[copy\nto approve]",
                       "[TODO", "[TODO_FIXME]", "[TBD", "[placeholder", "[PLACEHOLDER]"):
            for source in (f"<p>{marker}</p>", f'<img alt="{marker}">',
                           f'<button aria-label="{marker}"></button>'):
                with self.subTest(source=source):
                    self.assertTrue(build.check_html_placeholders({fixture: source}))
        self.assertTrue(build.check_html_placeholders({fixture: '<img alt="&#91;line to approve&#93;">'}))
        self.assertEqual(build.check_html_placeholders({fixture: '<img alt="Ophiasoul symbol">'}), [])
        self.assertEqual(build.check_html_placeholders({fixture: "<p>Conditions [4].</p>"}), [])

    def test_check_mode_fails_on_fixture_placeholder_and_passes_without_it(self):
        # A complete standalone page keeps unrelated HTML checks valid.
        clean = (build.ROOT / "404.html").read_text(encoding="utf-8")
        with tempfile.NamedTemporaryFile(dir=build.ROOT, prefix=".placeholder-fixture-", suffix=".html") as fixture:
            path = Path(fixture.name)
            for marker in ("", "[line to approve]", "[other text to approve]", "[TODO", "[TBD", "[placeholder"):
                with self.subTest(marker=marker):
                    source = clean.replace("</body>", f'<img alt="{marker}"></body>')
                    path.write_text(source, encoding="utf-8")
                    errors = StringIO()
                    with redirect_stdout(StringIO()), redirect_stderr(errors):
                        result = build.main(["--check"])
                    self.assertEqual(result, 1 if marker else 0)
                    if marker:
                        self.assertIn(f"{path.name} contains unapproved placeholder text", errors.getvalue())
            path.write_text(clean, encoding="utf-8")
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                self.assertEqual(build.main(["--check"]), 0)

    def pair(self, spanish, english):
        return [{"name": name, "meta": {"lang": lang, "output": output, "alt": alt},
                 "blocks": [{"lines": text.splitlines()}]}
                for name, lang, output, alt, text in (
                    ("fixture", "es", "fixture.html", "en/fixture.html", spanish),
                    ("en/fixture", "en", "en/fixture.html", "fixture.html", english))]

    def test_numbers_accept_separator_changes_dates_and_link_targets(self):
        pages = self.pair("MXN 1,900; 2.500; 3000; 2026-12-10; 1983",
                          "MXN 1900; 2,500; 3.000; 2026-12-10; [Source](report-1983)")
        self.assertEqual(build.check_twin_numbers(pages), [])

    def test_numbers_ignore_comment_lines_but_count_dates_and_links(self):
        pages = self.pair("%% 999\n  %% 888\n4; [Source](report-2025-03-28)", "4")
        problems = build.check_twin_numbers(pages)
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].message, "missing numbers from Spanish twin: 03, 2025, 28")
        pages[1]["blocks"][0]["lines"] += ["%% 2025-03-28"]
        self.assertEqual(build.check_twin_numbers(pages)[0].message, problems[0].message)

    def test_written_numbers_and_unrelated_pairs_cannot_hide_missing_digits(self):
        pages = self.pair("95", "ninety-five")
        pages += self.pair("95", "95")
        pages[-2]["meta"].update(output="other.html", alt="en/other.html")
        pages[-1]["meta"].update(output="en/other.html", alt="other.html")
        self.assertEqual(len(build.check_twin_numbers(pages)), 1)

    def test_check_mode_fails_when_an_english_twin_loses_a_number(self):
        pages = deepcopy(build.load_pages(None))
        home = next(page for page in pages if page["name"] == "en/home")
        for block in home["blocks"]:
            block["lines"] = [line.replace("Months 2 and 3", "Months 2 and 9") for line in block["lines"]]
        errors = StringIO()
        with patch.object(build, "load_pages", return_value=pages), redirect_stdout(StringIO()), redirect_stderr(errors):
            self.assertEqual(build.main(["--check"]), 1)
        self.assertIn("missing numbers from Spanish twin: 3", errors.getvalue())

    def test_current_pairs_preserve_all_numbers_without_exceptions(self):
        self.assertEqual(build.check_twin_numbers(build.load_pages(None)), [])

    def test_only_localised_package_button_prices_are_exempt(self):
        pages = deepcopy(build.load_pages(None))
        home = next(page for page in pages if page["name"] == "home")
        for block in home["blocks"]:
            block["lines"] = [line.replace("$138,750", "$138,751") for line in block["lines"]]
        problems = build.check_twin_numbers(pages)
        self.assertEqual(problems, [])
        pages = self.pair("$138,750", "USD 7,500")
        self.assertEqual(build.check_twin_numbers(pages)[0].message, "missing numbers from Spanish twin: 138750")
        pages[0]["name"] = "home"
        self.assertEqual(build.check_twin_numbers(pages)[0].message, "missing numbers from Spanish twin: 138750")


if __name__ == "__main__":
    unittest.main(verbosity=2)
