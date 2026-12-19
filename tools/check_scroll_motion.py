#!/usr/bin/env python3
"""Offline markup, CSS and contrast checks. These do not measure browser layout."""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build

CSS = (ROOT / 'src/site.css').read_text()


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.nodes = []
        self.stack = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        node = {'tag': tag, 'attrs': dict(attrs), 'text': '', 'parents': self.stack[:]}
        self.nodes.append(node)
        if tag not in ('img', 'meta', 'link', 'input', 'hr', 'br', 'stop'):
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]['tag'] == tag:
                del self.stack[i:]
                break

    def handle_data(self, text):
        for node in self.stack:
            node['text'] += text

    def with_class(self, name):
        return [n for n in self.nodes if name in n['attrs'].get('class', '').split()]


def rules(source, context=()):
    """Keep media contexts, unlike a flat selector regexp."""
    source = re.sub(r'/\*.*?\*/', '', source, flags=re.S)
    offset = 0
    while '{' in source[offset:]:
        start = source.index('{', offset)
        selector = source[offset:start].strip()
        depth, end = 1, start + 1
        while depth:
            depth += (source[end] == '{') - (source[end] == '}')
            end += 1
        body = source[start + 1:end - 1]
        if selector.startswith(('@media', '@supports')):
            yield from rules(body, context + (selector,))
        elif not selector.startswith('@keyframes'):
            yield selector, body, context
        offset = end


def contrast(a, b):
    def luminance(colour):
        channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return sum(c * w for c, w in zip(linear, (0.2126, 0.7152, 0.0722)))
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


class ScrollMotionChecks(unittest.TestCase):
    def test_connector_uses_non_degenerate_user_space_gradient(self):
        self.assertIn('stroke: url(#flow-track-metal)',
                      next(body for sel, body, _ in rules(CSS) if sel == '.flow-track'))
        for prefix in ('', 'preview/light/', 'preview/dark/', 'preview/mix/'):
            for lang in ('', 'en/'):
                page = Page((ROOT / prefix / lang / 'caio.html').read_text())
                gradient = next(n for n in page.nodes if n['attrs'].get('id') == 'flow-track-metal')
                attrs = gradient['attrs']
                self.assertEqual(attrs['gradientunits'], 'userSpaceOnUse')
                self.assertEqual([float(attrs[k]) for k in ('x1', 'y1', 'x2', 'y2')], [100, 24, 500, 24])
                self.assertEqual(page.with_class('flow-track')[0]['attrs']['d'], 'M100 24H500')
                stops = [n for n in page.nodes if n['tag'] == 'stop' and gradient in n['parents']]
                self.assertEqual([float(n['attrs']['offset']) for n in stops], [0, .38, .52, .7, 1])
                for stop in stops:
                    self.assertRegex(stop['attrs']['stop-color'], r'^#[0-9A-F]{6}$')
                    self.assertEqual(stop['attrs'].get('stop-opacity', '1'), '1')
                # Both gaps between the three 48-unit Lucide nodes use the opaque gradient.
                for start, end in ((124, 276), (324, 476)):
                    self.assertTrue(float(attrs['x1']) <= start < end <= float(attrs['x2']))
                self.assertEqual(len(page.with_class('flow-glyph')), 3)
                self.assertTrue(all(n['tag'] == 'g' for n in page.with_class('flow-node')))
                self.assertEqual(len(page.with_class('flow-spark')), 1)

    def test_home_structure_and_no_script_fallback_in_every_theme(self):
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for lang in ("", "en/"):
                source = (ROOT / prefix / lang / "index.html").read_text()
                page = Page(source)
                root = next(n for n in page.nodes if n["tag"] == "html")
                expected_ground = "light" if prefix == "preview/light/" else "dark" if prefix == "preview/dark/" else "mix"
                self.assertEqual(root["attrs"]["data-ground"], expected_ground)
                sections = [n["attrs"]["id"] for n in page.nodes if n["tag"] == "section"]
                self.assertEqual(sections, ["b01", "work-with", "personas", "recorrido", "nosotros", "paquetes", "preguntas", "agenda"])
                self.assertEqual(len([n for n in page.nodes if n["tag"] == "h1"]), 1)
                # the seven FAQ disclosures in the page body; the header holds exactly one more, the menu
                in_main = lambda n: any(p["tag"] == "main" for p in n["parents"])
                in_header = lambda n: any(p["tag"] == "header" for p in n["parents"])
                self.assertEqual(len([n for n in page.nodes if n["tag"] == "details" and in_main(n)]), 7)
                self.assertEqual(len([n for n in page.nodes if n["tag"] == "summary" and in_main(n)]), 7)
                self.assertEqual([n["attrs"].get("class") for n in page.nodes if n["tag"] == "details" and not in_main(n)], ["menu"])
                self.assertEqual(len([n for n in page.nodes if n["tag"] == "summary" and in_header(n)]), 1)
                self.assertEqual(len([n for n in page.nodes if n["tag"] in ("details", "summary")]), 16)
                self.assertEqual(len(page.with_class("outcome-card")), 3)
                self.assertEqual(len(page.with_class("ml-prog")), 6)
                self.assertEqual(len(page.with_class("outcome-icon")), 3)
                self.assertEqual(len(page.with_class("capability-icon")), 9)
                for removed in ('class="fill"', 'log-tick', 'log-bar'):
                    self.assertNotIn(removed, source)
                self.assertEqual(page.with_class("outcome-toggle"), [])
                self.assertEqual(len(page.with_class("outcome-panel")), 3)
                for panel in page.with_class("outcome-panel"):
                    self.assertNotIn("hidden", panel["attrs"])
                    self.assertTrue(panel["text"].strip())
                progress = page.with_class("ml-prog")
                for svg, screen in zip(progress, range(1, 7)):
                    self.assertEqual(svg["attrs"]["viewbox"], "0 0 7 2")
                    nodes = [n for n in page.nodes if svg in n["parents"] and
                             n["attrs"].get("class") in ("mp-dot-on", "mp-dot-now")]
                    self.assertEqual(len(nodes), screen)
                    self.assertEqual(nodes[-1]["attrs"]["class"], "mp-dot-now")
                self.assertEqual(len(page.with_class("home-phases")), 1)
                self.assertEqual(len(page.with_class("tag")), 9)
                self.assertEqual([n["attrs"]["aria-pressed"] for n in page.with_class("tag")], ["true"] + ["false"] * 8)
                copies = [n for n in page.nodes if "data-tag-copy" in n["attrs"]]
                self.assertEqual(len(copies), 9)
                self.assertTrue(all("hidden" not in n["attrs"] and n["text"].strip() for n in copies))
                self.assertEqual(page.with_class("tagpanel")[0]["attrs"]["aria-live"], "polite")
                viewport = page.with_class("logo-clip")[0]["attrs"]
                self.assertEqual(viewport["tabindex"], "0")
                self.assertEqual(viewport["aria-labelledby"], "work-with-title")
                toggle = page.with_class("logo-toggle")[0]["attrs"]
                self.assertEqual(toggle["aria-pressed"], "false")
                self.assertEqual(toggle["aria-label"], "Pause the carousel" if lang else "Pausar el carrusel")
                statement = next(n for n in page.nodes if n["attrs"].get("id") == "h-personas")
                self.assertEqual(statement["tag"], "h2")
                self.assertIn("statement", statement["attrs"].get("class", ""))
                product = Page((ROOT / prefix / lang / "caio.html").read_text())
                self.assertEqual(len(product.with_class("ml-prog")), 7)
                self.assertEqual(len(product.with_class("flow-node")), 3)
                self.assertEqual(len(product.with_class("flow-pulse")), 0)
                labels = product.with_class("flow-labels")[0]
                original = (ROOT / "content" / lang / "caio.md").read_text().casefold()
                for node in product.nodes:
                    if node["tag"] == "li" and labels in node["parents"]:
                        self.assertNotIn("\u00ad", node["text"])
                        self.assertIn(node["text"].casefold(), original)

    def test_served_pages_have_no_reveals_tabs_or_tone_overlays(self):
        for path in list(ROOT.glob("*.html")) + list((ROOT / "en").glob("*.html")) + list((ROOT / "preview").rglob("*.html")):
            for token in ("statement-word", "statement-pending", "scroll-statement", "motion-reveal", "section-tabs", "band-ground", "band-edge", "flow-pulse"):
                self.assertNotIn(token, path.read_text(), str(path))
        self.assertNotIn("animation-timeline", CSS)
        self.assertNotIn("section-tone", CSS)
        self.assertNotIn("offer-pulse", CSS)

    def test_static_dark_close_uses_opaque_ground_and_aa_inks(self):
        dark = next(body for selector, body, context in rules(CSS)
                    if selector.startswith(':root[data-ground="dark"]') and context == ("@media screen",))
        ground = re.search(r"--ground: (#[0-9A-F]+);", dark)[1]
        self.assertEqual(ground, "#0B0B17")
        for token in ("ink", "ink-2", "head-1", "head-2", "accent-text", "link"):
            ink = re.search(r"--" + token + r": (#[0-9A-F]+);", dark)[1]
            ratio = contrast(ink, ground)
            self.assertGreaterEqual(ratio, 4.5, token)
            print(f"{token}: {ink} on {ground} = {ratio:.2f}:1")
        self.assertNotRegex(CSS, r"(?:band-opacity|section-tone)")
        for filename in ("caio-panel-compare.html", "en/caio-panel-compare.html"):
            self.assertFalse((ROOT / filename).exists())
        self.assertRegex((ROOT / "_config.yml").read_text(), r"(?m)^  - tools$")

    def test_header_has_no_hidden_state(self):
        # the header is visible from the top on every page, on screen and in print: no rule may hide it
        for selector, body, context in rules(CSS):
            self.assertNotIn("header-ready", selector)
            if re.search(r"(?:^|[\s,])\.bar(?![\w-])", selector):
                self.assertNotRegex(body, r"opacity:\s*0(?:;|\s)|visibility:\s*hidden|transform:\s*translateY", selector)


if __name__ == "__main__":
    unittest.main(verbosity=2)
