#!/usr/bin/env python3
"""Test browser-response accounting without starting Chrome."""
import gzip
import zlib


def gzip_like_node(data: bytes) -> bytes:
    """Node's zlib.gzipSync(level 9): a gzip wrapper from zlib itself (wbits 31), not Python's gzip module header."""
    c = zlib.compressobj(9, zlib.DEFLATED, 31)
    return c.compress(data) + c.flush()
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "http://127.0.0.1:8123"


class PageWeightTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def node(self, expression, payload):
        script = '''import {readFileSync} from 'node:fs';
import {PHONE_BUDGET_BYTES, DESKTOP_BUDGET_BYTES, IMAGE_BUDGET_BYTES,
        accountResponses, transferSize} from './tools/page_weight.mjs';
const input = JSON.parse(readFileSync(0, 'utf8'));
console.log(JSON.stringify(''' + expression + '));'
        result = subprocess.run(["node", "--input-type=module", "-e", script],
                                input=json.dumps(payload), text=True, capture_output=True, cwd=ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def measure(self, responses, device="phone"):
        return self.node("accountResponses(input.root, input.origin, 'index.html', input.device, input.responses)",
                         {"root": str(self.root), "origin": ORIGIN, "device": device, "responses": responses})

    def response(self, path, **kwargs):
        return {"url": ORIGIN + "/" + path, "status": 200, **kwargs}

    def test_budget_constants(self):
        self.assertEqual(self.node("[PHONE_BUDGET_BYTES, DESKTOP_BUDGET_BYTES, IMAGE_BUDGET_BYTES]", {}),
                         [512_000, 1_024_000, 256_000])

    def test_gzip_level_nine_for_all_text_types_and_raw_for_other_files(self):
        data = b"Page and resource accounting. " * 800
        for extension in ("html", "css", "js", "mjs", "svg", "json", "HTML", "webp", "woff", "png"):
            with self.subTest(extension=extension):
                path = self.write("asset." + extension, data)
                size = self.node("transferSize(input.path, readFileSync(input.path))", {"path": str(path)})
                if extension in {"webp", "woff", "png"}:
                    self.assertEqual(size, len(data))
                else:
                    # Node bundles its own zlib build, so a level-9 gzip of the same bytes can differ from
                    # Python's by a byte or two. Text must be gzipped (far below raw) and match zlib closely.
                    self.assertLess(size, len(data) // 10)
                    self.assertLessEqual(abs(size - len(gzip_like_node(data))), 8)

    def test_url_deduplication_ignores_fragments_but_retains_queries(self):
        self.write("assets/a b.webp", b"x" * 70)
        responses = [self.response("assets/a%20b.webp?v=1"), self.response("assets/a%20b.webp?v=1#paint"),
                     self.response("assets/a%20b.webp?v=2")]
        result = self.measure(responses)
        self.assertEqual(result["total"], 140)
        self.assertEqual(len(result["files"]), 2)
        self.assertFalse(result["failures"])

    def test_external_urls_are_listed_once_and_not_counted(self):
        result = self.measure([{"url": "https://example.invalid/image.webp"},
                               {"url": "https://example.invalid/image.webp#fragment"},
                               {"url": "http://localhost:8123/site.js"}, {"url": "data:image/png,embedded"}])
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["external"], ["http://localhost:8123/site.js", "https://example.invalid/image.webp"])
        self.assertFalse(result["failures"])

    def test_phone_image_limit_is_inclusive_and_desktop_has_no_image_limit(self):
        path = self.write("image.webp", b"x" * 256_000)
        response = self.response("image.webp", type="Image")
        self.assertFalse(self.measure([response])["failures"])
        path.write_bytes(path.read_bytes() + b"x")
        result = self.measure([response])
        self.assertEqual(len(result["failures"]), 1)
        self.assertIn("image image.webp", result["failures"][0])
        self.assertFalse(self.measure([response], "desktop")["failures"])

    def test_page_limits_are_inclusive_for_both_devices(self):
        for device, budget in (("phone", 512_000), ("desktop", 1_024_000)):
            with self.subTest(device=device):
                path = self.write("font.woff", b"x" * budget)
                self.assertFalse(self.measure([self.response("font.woff")], device)["failures"])
                path.write_bytes(path.read_bytes() + b"x")
                self.assertEqual(len(self.measure([self.response("font.woff")], device)["failures"]), 1)

    def test_only_observed_files_count_and_largest_three_are_reported(self):
        for name, size in (("a.webp", 30), ("b.webp", 10), ("c.webp", 20), ("d.webp", 40), ("unused.webp", 900_000)):
            self.write(name, b"x" * size)
        result = self.measure([self.response(name) for name in ("a.webp", "b.webp", "c.webp", "d.webp")])
        self.assertEqual(result["total"], 100)
        self.assertEqual([file["path"] for file in result["largest"]], ["d.webp", "a.webp", "c.webp"])
        self.assertFalse(result["failures"])

    def test_missing_and_failed_local_responses_fail(self):
        self.write("exists.webp", b"x")
        result = self.measure([self.response("missing.webp"), self.response("exists.webp", status=404)])
        self.assertEqual(result["total"], 0)
        self.assertEqual(len(result["failures"]), 2)

    def test_extensionless_and_directory_requests_resolve_like_the_server(self):
        self.write("en/index.html", b"<h1>Home</h1>")
        self.write("en/page.html", b"<h1>Page</h1>")
        result = self.measure([self.response("en/"), self.response("en/page")])
        self.assertEqual([f["path"] for f in result["files"]], ["en/index.html", "en/page.html"])
        self.assertFalse(result["failures"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
