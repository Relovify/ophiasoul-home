#!/usr/bin/env python3
"""Offline regression fixtures for first-load accounting."""
import gzip
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.check_page_weight import (
    IMAGE_BUDGET_BYTES, PAGE_BUDGET_BYTES, largest_candidate, measure_page,
)


class PageWeightTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value.encode("utf-8") if isinstance(value, str) else value)
        return path

    def measure(self, source, name="index.html", overrides=None):
        page = self.write(name, source)
        return measure_page(self.root, page, overrides)

    def test_picture_uses_largest_webp_and_skips_fallback_and_lazy_picture(self):
        self.write("large.webp", b"x" * 100)
        result = self.measure('<picture><source type="image/webp" srcset="small.webp 100w, large.webp 200w">'
                              '<img src="missing.png"></picture><picture><source type="image/webp" '
                              'srcset="lazy.webp"><img src="lazy.png" loading="lazy"></picture>')
        self.assertEqual(set(result.files), {"index.html", "large.webp"})
        self.assertFalse(result.failures)
        self.assertEqual(largest_candidate("one.webp 1x, two.webp 2x"), "two.webp")

    def test_plain_srcset_relative_root_paths_queries_and_deduplication(self):
        self.write("assets/large.webp", b"x" * 50)
        result = self.measure('<img srcset="missing.webp 200w, ../assets/large.webp?v=1 800w">'
                              '<img src="/assets/large.webp?v=2#crop">', "en/index.html")
        self.assertEqual(set(result.files), {"en/index.html", "assets/large.webp"})
        self.assertEqual(result.images, {"assets/large.webp": 50})

    def test_css_imports_fonts_inline_urls_and_cycles(self):
        self.write("assets/site.css", '@import "nested.css"; a {background:url(pic.webp)} '
                   '@supports (background:url(probe.avif)) {a {color:red}}')
        self.write("assets/nested.css", '@import url(site.css); @font-face {src:url(font.woff2)}')
        self.write("assets/pic.webp", b"x" * 30)
        self.write("assets/font.woff2", b"y" * 40)
        result = self.measure('<head><link rel="stylesheet" href="../assets/site.css">'
                              '<style>a{background:url(../assets/pic.webp)}</style></head>'
                              '<div style="background:url(/assets/pic.webp)"></div>', "en/index.html")
        self.assertFalse(result.failures)
        self.assertEqual(len(result.files), 5)
        self.assertEqual(result.files["assets/font.woff2"], 40)
        self.assertEqual(result.files["assets/site.css"], len(gzip.compress(
            (self.root / "assets/site.css").read_bytes(), compresslevel=9, mtime=0)))

    def test_head_scripts_preloads_and_body_script_timing(self):
        for name in ("head.js", "sync.js", "photo.webp"):
            self.write(name, b"x" * 10)
        result = self.measure('<head><script src="head.js" defer></script>'
                              '<link rel="preload" as="image" href="missing.png" '
                              'imagesrcset="missing.webp 200w, photo.webp 400w"></head>'
                              '<script src="sync.js"></script><script src="deferred.js" defer></script>'
                              '<script src="asynchronous.js" async></script><img src="lazy.png" loading="lazy">')
        self.assertFalse(result.failures)
        self.assertEqual(set(result.files), {"index.html", "head.js", "sync.js", "photo.webp"})

    def test_missing_references_fail_and_external_urls_do_not_fetch(self):
        result = self.measure('<head><link rel="stylesheet" href="absent.css">'
                              '<script src="https://example.invalid/site.js"></script></head>'
                              '<img src="//example.invalid/image.webp"><img src="absent.png">')
        self.assertEqual(result.missing, {"absent.css", "absent.png"})
        self.assertEqual(len(result.failures), 2)
        self.assertEqual(len(result.external), 2)

    def test_data_urls_fragments_and_templates_add_no_files(self):
        result = self.measure('<style>a{background:url("data:image/svg+xml,%3Csvg/%3E");fill:url(#paint)}</style>'
                              '<template><img src="template.png"></template><svg><use href="#symbol"/></svg>')
        self.assertFalse(result.failures)
        self.assertEqual(set(result.files), {"index.html"})

    def test_base_href_and_encoded_paths(self):
        self.write("assets/a b.webp", b"x")
        result = self.measure('<head><base href="/assets/"></head><img src="a%20b.webp">', "en/index.html")
        self.assertFalse(result.failures)
        self.assertIn("assets/a b.webp", result.files)

    def test_pending_assets_are_measured_without_writing_them(self):
        pending = self.root / "pending.webp"
        result = self.measure('<img src="pending.webp">', overrides={pending: b"x" * 25})
        self.assertFalse(result.failures)
        self.assertFalse(pending.exists())
        self.assertEqual(result.files["pending.webp"], 25)

    def test_image_limit_is_independent_of_page_limit_and_inclusive(self):
        image = self.write("image.webp", b"x" * IMAGE_BUDGET_BYTES)
        result = self.measure('<img src="image.webp">')
        self.assertFalse(result.failures)
        image.write_bytes(b"x" * (IMAGE_BUDGET_BYTES + 1))
        result = measure_page(self.root, self.root / "index.html")
        self.assertLess(result.total, PAGE_BUDGET_BYTES)
        self.assertEqual(len(result.failures), 1)
        self.assertIn("image image.webp", result.failures[0])

    def test_page_limit_is_inclusive_and_counts_separate_files(self):
        page = self.write("index.html", '<img src="a.webp"><img src="b.webp">')
        html_size = len(gzip.compress(page.read_bytes(), compresslevel=9, mtime=0))
        self.write("a.webp", b"x" * IMAGE_BUDGET_BYTES)
        image = self.write("b.webp", b"x" * (PAGE_BUDGET_BYTES - html_size - IMAGE_BUDGET_BYTES))
        result = measure_page(self.root, page)
        self.assertEqual(result.total, PAGE_BUDGET_BYTES)
        self.assertFalse(result.failures)
        image.write_bytes(image.read_bytes() + b"x")
        result = measure_page(self.root, page)
        self.assertEqual(result.total, PAGE_BUDGET_BYTES + 1)
        self.assertEqual(len(result.failures), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
