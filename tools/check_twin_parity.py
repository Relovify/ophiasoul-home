#!/usr/bin/env python3
"""Offline regression checks for the content twin contract."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build


class TwinParityChecks(unittest.TestCase):
    def setUp(self):
        self.pages = build.load_pages(None)

    def page(self, source):
        return next(p for p in self.pages if p["name"] == source)

    def problems(self):
        return build.check_twin_parity(self.pages)

    def test_current_content_passes_with_only_the_explicit_backlog(self):
        self.assertEqual(self.problems(), [])
        self.assertEqual(build.PENDING_TWINS, set())

    def test_missing_twin_fails_in_both_directions(self):
        for source, remaining in (("home", "en/home"), ("en/caio", "caio")):
            with self.subTest(source=source):
                with patch.object(self, "pages", [p for p in self.pages if p["name"] != source]):
                    self.assertTrue(any(p.page == remaining and "needs" in p.message for p in self.problems()))

    def test_alt_links_must_be_reciprocal(self):
        self.page("en/home")["meta"].pop("alt")
        problems = self.problems()
        self.assertTrue(any(p.page == "home" and "link back" in p.message for p in problems))
        self.assertTrue(any(p.page == "en/home" and "needs" in p.message for p in problems))

    def test_self_and_same_language_links_fail(self):
        for target in ("en/index.html", "en/caio.html"):
            with self.subTest(target=target):
                self.page("en/home")["meta"]["alt"] = target
                self.assertTrue(any("other language" in p.message for p in self.problems()))

    def test_id_changes_and_order_changes_fail(self):
        blocks = self.page("en/caio")["blocks"]
        blocks[1], blocks[2] = blocks[2], blocks[1]
        self.assertTrue(any("same block ids" in p.message for p in self.problems()))
        blocks[1], blocks[2] = blocks[2], blocks[1]
        blocks[1]["options"]["id"] = "changed"
        self.assertTrue(any("same block ids" in p.message for p in self.problems()))

    def test_missing_block_and_implicit_id_changes_fail(self):
        self.page("en/conditions")["blocks"].pop(-2)
        self.assertTrue(any(p.page == "en/conditions" and "same block ids" in p.message for p in self.problems()))
        self.pages = build.load_pages(None)
        self.page("en/home")["blocks"][0]["options"].pop("id")
        self.page("en/home")["blocks"][0]["number"] = "99"
        self.assertTrue(any("same block ids" in p.message for p in self.problems()))

    def test_noindex_about_and_conditions_still_need_twins(self):
        for source in ("en/quien-esta-detras", "en/conditions"):
            with self.subTest(source=source):
                with patch.object(self, "pages", [p for p in self.pages if p["name"] != source]):
                    self.assertTrue(self.problems())

    @patch.object(build, "PENDING_TWINS", {"lista-de-verificacion.md"})
    def test_completed_pending_page_must_leave_the_set(self):
        self.pages = [p for p in self.pages if p["name"] != "en/lista-de-verificacion"]
        original = self.page("lista-de-verificacion")
        twin = deepcopy(original)
        twin.update(name="en/lista-de-verificacion", path=build.CONTENT / "en/lista-de-verificacion.md")
        twin["meta"].update(output="en/checklist.html", lang="en", alt="lista-de-verificacion.html")
        original["meta"]["alt"] = "en/checklist.html"
        self.pages.append(twin)
        self.assertTrue(any("remove it from PENDING_TWINS" in p.message for p in self.problems()))
        with patch.object(build, "PENDING_TWINS", build.PENDING_TWINS - {"lista-de-verificacion.md"}):
            self.assertEqual(self.problems(), [])

    @patch.object(build, "PENDING_TWINS", {"lista-de-verificacion.md"})
    def test_pending_twin_without_alt_still_forces_backlog_removal(self):
        self.pages = [p for p in self.pages if p["name"] != "en/lista-de-verificacion"]
        twin = deepcopy(self.page("lista-de-verificacion"))
        twin.update(name="en/lista-de-verificacion", path=build.CONTENT / "en/lista-de-verificacion.md")
        twin["meta"].update(output="en/checklist.html", lang="en")
        self.pages.append(twin)
        self.assertTrue(any("remove it from PENDING_TWINS" in p.message for p in self.problems()))

    @patch.object(build, "PENDING_TWINS", {"lista-de-verificacion.md"})
    def test_renamed_pending_twin_is_found_by_its_backlink(self):
        self.pages = [p for p in self.pages if p["name"] != "en/lista-de-verificacion"]
        twin = deepcopy(self.page("lista-de-verificacion"))
        twin.update(name="en/checklist", path=build.CONTENT / "en/checklist.md")
        twin["meta"].update(output="en/checklist.html", lang="en", alt="lista-de-verificacion.html")
        self.pages.append(twin)
        self.assertTrue(any("remove it from PENDING_TWINS" in p.message for p in self.problems()))

    def test_source_folder_must_match_the_language(self):
        self.page("en/home")["meta"]["lang"] = "es"
        self.assertTrue(any("source folder" in p.message for p in self.problems()))


if __name__ == "__main__":
    unittest.main()
