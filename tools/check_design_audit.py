#!/usr/bin/env python3
"""Offline checks for generated metadata, keyboard targets and calculator fallback."""
from html.parser import HTMLParser
from pathlib import Path
from fnmatch import fnmatchcase
import html
import hashlib
import importlib.util
import re
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch
import tempfile
from urllib.parse import unquote, urlsplit
from check_scroll_motion import Page as MotionPage, contrast, rules

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("site_build", ROOT / "build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


def served_html():
    excludes = []
    in_exclude = False
    for line in (ROOT / "_config.yml").read_text(encoding="utf-8").splitlines():
        if re.match(r"^exclude:\s*(?:#.*)?$", line):
            in_exclude = True
        elif line and not line[0].isspace() and not line.startswith("#"):
            in_exclude = False
        elif in_exclude and re.match(r"\s+-\s+", line):
            value = re.sub(r"\s+-\s+", "", line, count=1)
            excludes.append(re.split(r"\s+#", value, maxsplit=1)[0].strip().strip("\"'").strip("/"))
    for path in sorted(ROOT.rglob("*.html")):
        relative = path.relative_to(ROOT)
        candidates = [relative.as_posix(), *(parent.as_posix() for parent in relative.parents)]
        if path.is_file() and not any(fnmatchcase(candidate, excluded)
                                      for candidate in candidates for excluded in excludes):
            yield path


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
    def test_review_links_have_exact_copy_and_their_own_paragraphs(self):
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for lang in ("es", "en"):
                folder = "en/" if lang == "en" else ""
                home = (ROOT / (prefix + folder + "index.html")).read_text()
                page = MotionPage(home)
                faq = next(n for n in page.nodes if n["attrs"].get("id") == "preguntas")
                folds = [n for n in page.nodes if n["tag"] == "details" and faq in n["parents"]]
                self.assertEqual(len(folds), 7)
                self.assertTrue(all("float-card" in n["attrs"]["class"].split() for n in folds))
                for index, label, target in ((3, "See the guarantee conditions" if lang == "en" else "Consulta las condiciones.", "conditions" if lang == "en" else "condiciones"),
                                             (5, "Checklist" if lang == "en" else "Lista de verificación", "ai-vendor-checklist" if lang == "en" else "lista-de-verificacion")):
                    anchors = [n for n in page.nodes if n["tag"] == "a" and folds[index] in n["parents"]]
                    self.assertEqual(len(anchors), 1)
                    anchor = anchors[0]
                    self.assertEqual(anchor["text"], label)
                    self.assertEqual(anchor["attrs"]["href"], target + (".html" if prefix else "") + ("#garantia" if index == 3 else ""))
                    parent = anchor["parents"][-1]
                    self.assertEqual(parent["tag"], "p")
                    self.assertEqual(parent["text"], label)
                    self.assertIn("link-line", parent["attrs"]["class"].split())
                    if index == 3:
                        self.assertIn("conditions-link", parent["attrs"]["class"].split())
                self.assertNotIn("Sin costo y sin registro", home)
                self.assertNotIn("Free, with no sign-up", home)
                for filename, label in (("index.html", "Questions" if lang == "en" else "Preguntas"),
                                        ("caio.html", "6 questions" if lang == "en" else "6 preguntas")):
                    source = (ROOT / (prefix + folder + filename)).read_text()
                    agenda = source.split('id="agenda"', 1)[1].split("</section>", 1)[0]
                    self.assertRegex(agenda, r'<p>[^<]+</p>\s*<p class="link-line"><a href="[^"]+">' + label + r'</a></p>')
        css = {selector: body for selector, body, context in rules((ROOT / "src/site.css").read_text()) if not context}
        self.assertIn("font-size: var(--fs-caption)", css['.home-section#preguntas .fold .link-line'])
        # a conditions footnote: its own line, 14 px, underlined, 12-18 px above
        footnote = css['.conditions-link, .home-section#preguntas .fold .conditions-link']
        self.assertIn("font-size: var(--fs-caption)", footnote)
        self.assertRegex(footnote, r"margin: 1[2-8]px 0 0")
        self.assertIn("text-decoration-line: underline", css['.conditions-link a'])

    def test_shared_footer_labels_and_taglines_are_exact_on_every_page(self):
        labels = {
            "es": {"aviso-de-privacidad": "Privacidad", "condiciones": "Condiciones", "caio": "Dirección de IA", "quien-esta-detras": "Conócenos", "explicacion-consultoria": "Metodología"},
            "en": {"privacy-notice": "Privacy", "conditions": "Conditions", "caio": "AI Leadership", "about": "About us", "how-we-work": "Methodology"},
        }
        for path in served_html():
            source = path.read_text()
            page = MotionPage(source)
            lang = next(n["attrs"]["lang"] for n in page.nodes if n["tag"] == "html")
            taglines = page.with_class("foot-tagline")
            self.assertEqual(len(taglines), 1, path)
            self.assertEqual(taglines[0]["text"], build.FOOTER_TAGLINES[lang], path)
            footers = page.with_class("foot")
            self.assertEqual(len(footers), 1, path)
            calculator = {"es": "Calculadora de tiempo y valor", "en": "Time-value calculator"}[lang]
            for anchor in [n for n in page.nodes if n["tag"] == "a" and footers[0] in n["parents"]]:
                target = Path(urlsplit(anchor["attrs"]["href"]).path).name.removesuffix(".html")
                if urlsplit(anchor["attrs"]["href"]).fragment == "calculator":
                    self.assertEqual(target, "caio", path)
                    self.assertEqual(anchor["text"], calculator, path)
                elif target in labels[lang]:
                    self.assertEqual(anchor["text"], labels[lang][target], path)

    def test_estimate_button_has_exact_label_and_blue_aa_contrast(self):
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for folder, label in (("", "Mi estimación"), ("en/", "My estimate")):
                page = MotionPage((ROOT / (prefix + folder + "caio.html")).read_text())
                button = next(n for n in page.nodes if n["attrs"].get("id") == "estimate-open")
                self.assertEqual(button["tag"], "button")
                self.assertEqual(button["text"], label)
        css = {selector: body for selector, body, context in rules((ROOT / "src/site.css").read_text()) if not context}
        self.assertIn("background: #3F4FF0", css["#estimate-open"])
        self.assertIn("color: #FFFFFF", css["#estimate-open"])
        self.assertGreaterEqual(contrast("#FFFFFF", "#3F4FF0"), 4.5)
        self.assertGreaterEqual(contrast("#FFFFFF", "#3342D4"), 4.5)

    def test_document_floating_blocks_match_the_twins_and_never_touch(self):
        expected = {
            'condiciones.html': ['garantia'],
            'en/conditions.html': ['garantia'],
            'quien-esta-detras.html': ['recorrido', 'formacion'],
            'en/about.html': ['recorrido', 'formacion'],
            'explicacion-consultoria.html': ['promesa', 'preguntas'],
            'en/how-we-work.html': ['promesa', 'preguntas'],
            'lista-de-verificacion.html': ['b04', 'b07'],
            'en/ai-vendor-checklist.html': ['b04', 'b07'],
            'aviso-de-privacidad.html': ['datos', 'terceros', 'arco'],
            'en/privacy-notice.html': ['datos', 'terceros', 'arco'],
        }
        pages = build.load_pages(None)
        self.assertEqual({p['meta']['output'] for p in pages if p['meta']['layout'] == 'document'}, set(expected))
        expected.update({'index.html': ['recorrido'], 'en/index.html': ['recorrido']})
        for page in pages:
            output = page['meta']['output']
            blocks = page['blocks']
            floating = [b for b in blocks if 'float' in b['options']]
            with self.subTest(page=output):
                self.assertEqual([b['options'].get('id') or f"b{b['number']}" for b in floating], expected.get(output, []))
                self.assertTrue(all(b['kind'] in ('text', 'steps') for b in floating))
                self.assertLessEqual(len(floating), round(sum(b['kind'] in ('text', 'steps') for b in blocks) / 3))
                self.assertFalse(any('float' in a['options'] and 'float' in b['options'] for a, b in zip(blocks, blocks[1:])))
            for prefix in ('', 'preview/light/', 'preview/dark/', 'preview/mix/'):
                path = ROOT / (prefix + output)
                sections = Page(path.read_text()).elements('section')
                flags = ['is-floating' in s.get('class', '').split() for s in sections]
                with self.subTest(page=str(path.relative_to(ROOT))):
                    self.assertEqual([s['id'] for s, flag in zip(sections, flags) if flag], expected.get(output, []))
                    self.assertFalse(any(a and b for a, b in zip(flags, flags[1:])))

    def test_float_option_rejects_other_layouts_and_preserves_twin_parity(self):
        from copy import deepcopy
        pages = build.load_pages(None)
        self.assertEqual(build.check_twin_parity(pages), [])
        about = next(p for p in pages if p['meta']['output'] == 'quien-esta-detras.html')
        changed = deepcopy(pages)
        twin = next(p for p in changed if p['meta']['output'] == 'en/about.html')
        twin['blocks'][1]['options'].pop('float')
        self.assertTrue(any('float' in p.message for p in build.check_twin_parity(changed)))
        for layout, kind, value in (('screens', 'text', ''), ('document', 'cover', ''),
                                    ('document', 'note', ''), ('document', 'close', ''),
                                    ('document', 'footer', ''), ('document', 'text', 'true')):
            trial = deepcopy(about)
            trial['meta']['layout'] = layout
            trial['blocks'][1]['kind'] = kind
            trial['blocks'][1]['options']['float'] = value
            with self.subTest(layout=layout, kind=kind, value=value):
                self.assertTrue(any('bare option' in p.message for p in build.check_page(trial, {}, {}, [])))
        # Home permits only the process block. Other screens keep the original rule.
        for output in ('index.html', 'en/index.html'):
            home = next(p for p in pages if p['meta']['output'] == output)
            for sid in ('recorrido', 'personas', 'nosotros'):
                trial = deepcopy(home)
                block = next(b for b in trial['blocks'] if b['options'].get('id') == sid)
                block['options']['float'] = ''
                errors = [p for p in build.check_page(trial, {}, {}, []) if 'bare option' in p.message]
                with self.subTest(output=output, block=sid):
                    self.assertEqual(bool(errors), sid != 'recorrido')

    def test_float_styles_use_separate_blue_tokens_and_keep_print_surfaces(self):
        parsed = list(rules((ROOT / 'src/site.css').read_text()))
        default = {selector: body for selector, body, context in parsed if not context}
        panel = '[data-layout="document"] .is-floating > .wrap'
        self.assertIn('background: var(--card)', default[panel])
        self.assertIn('box-shadow: var(--float-shadow)', default[panel])
        self.assertIn('padding: 28px', default[panel])
        self.assertIn('border-radius: 12px', default[panel])
        self.assertIn('background: var(--float-accent)', default[panel + '::before'])
        self.assertIn('[data-layout="document"] .slide:not(.is-floating) + .slide:not(.is-floating) > .wrap', default)
        phone = {s: b for s, b, c in parsed if c == ('@media (max-width: 599.98px)',)}
        self.assertIn('padding: 20px', phone[panel])
        printed = {s: b for s, b, c in parsed if c == ('@media print',)}
        self.assertIn('break-inside: avoid', printed[panel])
        for selector, body, context in parsed:
            if '--float-shadow:' not in body:
                continue
            self.assertIn('--float-accent: #3F4FF0' if selector == ':root' else '--float-accent: #6B77FF', body)
            self.assertIn('--step-on: #3F4FF0' if selector == ':root' else '--step-on: #6B77FF', body)
            # a neutral shadow: no blue glow
            self.assertRegex(body, r'--float-shadow:\s*0 \d+px \d+px rgba\((?:0, 0, 0|37, 41, 74), \.?\d*\.?\d+\)')
            self.assertNotRegex(body, r'--float-shadow:[^;]*rgba\((?:75, 91, 255|113, 122, 184|63, 79, 240)')
            tokens = dict(re.findall(r'(--[\w-]+):\s*(#[0-9A-Fa-f]{6})', body))
            for ink in ('--ink', '--ink-2', '--link'):
                ratio = contrast(tokens[ink], tokens['--card'])
                self.assertGreaterEqual(ratio, 4.5, (selector, ink))
                print(f'Floating panel {ink} contrast = {ratio:.2f}:1')

    def test_season_flower_is_only_on_the_header_cta(self):
        # James: "the red christmas detail should just be on the top right CTA."
        for path in ROOT.rglob('*.html'):
            source = path.read_text()
            with self.subTest(page=str(path.relative_to(ROOT))):
                header_ctas = []
                for attrs, body in re.findall(r'<a\b([^>]*)>(.*?)</a>', source, re.S):
                    classes = dict(re.findall(r'([\w-]+)="([^"]*)"', attrs)).get('class', '').split()
                    if 'cta-head' in classes:
                        header_ctas.append(body)
                    else:
                        self.assertNotIn('class="cta-season"', body)
                self.assertEqual(source.count('class="cta-season"'), len(header_ctas))
                for body in header_ctas:
                    self.assertEqual(body.count('class="cta-season"'), 1)

    def test_caio_preloads_match_the_images_the_page_loads(self):
        for prefix in ('', 'preview/light/', 'preview/dark/', 'preview/mix/'):
            for language in ('', 'en/'):
                path = ROOT / prefix / language / 'caio.html'
                source = path.read_text()
                with self.subTest(page=f'{prefix}{language}caio.html'):
                    self.assertEqual(build.check_caio_preload(path, source), [])
                    page = Page(source)
                    webp = next(a for a in page.elements('source') if a.get('type') == 'image/webp' and build.MARK_WEBP in a.get('srcset', ''))
                    hero = next(a for a in page.elements('img') if a.get('class') == 'mark')
                    preloads = [a for a in page.elements('link') if a.get('rel') == 'preload' and a.get('as') == 'image']
                    (mark,) = preloads
                    self.assertNotIn('art-gears', mark['href'])
                    self.assertEqual(mark['type'], 'image/webp')
                    self.assertEqual(mark['imagesrcset'], webp['srcset'])
                    self.assertEqual(mark['imagesizes'], webp['sizes'])
                    self.assertEqual(mark['imagesizes'], hero['sizes'])
                    self.assertEqual((hero['fetchpriority'], hero['decoding']), ('high', 'async'))
                    for url in [a['href'] for a in preloads] + [item.split()[0] for item in webp['srcset'].split(',')]:
                        self.assertTrue((path.parent / url).is_file(), url)
                    cover, _, rest = source.partition('</section>')
                    self.assertNotIn('loading="lazy" decoding="async" class="cta-season"', cover)
                    if 'class="cta-season"' in rest:
                        self.assertNotIn('<img class="cta-season"', rest)

    def test_caio_preload_guard_rejects_mismatches(self):
        path = ROOT / 'caio.html'
        source = path.read_text()
        for before, after in (
            ('imagesizes="(min-width: 940px) 440px, 240px"', 'imagesizes="100vw"'),
            ('imagesrcset="assets/', 'imagesrcset="missing/'),
            ('fetchpriority="high">', 'fetchpriority="low">'),
            ('decoding="async" alt=""', 'alt=""'),
            ('width="480" height="480"', 'width="240" height="240"'),
        ):
            with self.subTest(before=before):
                self.assertIn(before, source)
                self.assertTrue(build.check_caio_preload(path, source.replace(before, after, 1)))
        with patch.object(Path, 'is_file', return_value=False):
            self.assertEqual(len(build.check_caio_preload(path, source)), 2)
        self.assertEqual(build.check_gears_preload(path, source), [])
        gears = ('<link rel="preload" as="image" href="assets/art-gears-dark-450.webp" type="image/webp" '
                 'media="(max-width: 619px)" fetchpriority="high">\n')
        self.assertTrue(build.check_caio_preload(path, source.replace('<link rel="stylesheet"', gears + '<link rel="stylesheet"', 1)))

    def test_standalone_root_clipping_and_disabled_button_contrast(self):
        for name in ("404.html", "solicitud.html", "en/request.html", "cuestionario-clickfocus.html", "questionnaire-joe-sampson.html"):
            source = (ROOT / name).read_text()
            styles = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", source, re.S))
            parsed = list(rules(styles))
            for root in ("html", "body"):
                self.assertTrue(any(root in [s.strip() for s in selector.split(",")]
                                    and re.search(r"overflow-x:\s*clip", body)
                                    for selector, body, context in parsed if not context), name)
            if name == "404.html":
                continue
            declarations = {selector: body for selector, body, _ in parsed}
            for selector, body, _ in parsed:
                if ":disabled" in selector:
                    self.assertNotRegex(body, r"(?:^|;)\s*opacity\s*:", (name, selector))
                if selector == ":root" or selector.endswith(".end"):
                    tokens = dict(re.findall(r"(--[\w-]+):\s*(#[0-9A-Fa-f]{6})", body))
                    if not tokens:   # the shared type-system :root carries sizes and gaps, no colours
                        continue
                    for button in (".go:disabled", ".ghost:disabled"):
                        disabled = declarations[button]
                        ink = tokens[re.search(r"color:var\((--[\w-]+)\)", disabled)[1]]
                        fill = tokens[re.search(r"--cta:var\((--[\w-]+)\)", disabled)[1]] if button.startswith(".go") else tokens["--ground"]
                        opacity_match = re.search(r"opacity\s*:\s*([\d.]+)", disabled)
                        opacity = float(opacity_match[1]) if opacity_match else 1
                        def composite(colour):
                            return "#" + "".join(f"{round(opacity * int(colour[i:i + 2], 16) + (1 - opacity) * int(tokens['--ground'][i:i + 2], 16)):02x}"
                                                 for i in (1, 3, 5))
                        ratio = contrast(composite(ink), composite(fill))
                        self.assertGreaterEqual(ratio, 4.5, (name, selector, button))
                        print(f"{name}: {button} contrast = {ratio:.2f}:1")

    def test_realistic_heading_contrast_on_both_real_ivory_pages(self):
        styles = {}
        for selector, body, context in rules((ROOT / "src/site.css").read_text()):
            if not context:
                styles.setdefault(selector, {}).update(re.findall(r"(?:^|;)\s*([\w-]+):\s*([^;]+)", body))
        self.assertEqual(styles[".estimate-ivory h3"]["color"], "#1F5F5B")
        self.assertNotIn(".estimate.realistic:not(.estimate-ivory) h3", styles)
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for folder in ("", "en/"):
                filename = prefix + folder + "caio.html"
                page = MotionPage((ROOT / filename).read_text())
                panels = page.with_class("realistic")
                self.assertEqual(len(panels), 1, filename)
                self.assertIn("estimate-ivory", panels[0]["attrs"]["class"].split())
                headings = [n for n in page.nodes if n["tag"] == "h3" and panels[0] in n["parents"]]
                self.assertEqual(len(headings), 1)
                panel_style = styles[".estimate.estimate-ivory"]
                ink, ground = styles[".estimate-ivory h3"]["color"], panel_style["background"]
                self.assertEqual((ink, ground), ("#1F5F5B", "#FBF9F5"))
                self.assertEqual(panel_style["--key"], ink)
                self.assertEqual(panel_style["--hairline"], "#C2A96A")
                ratio = contrast(ink, ground)
                self.assertGreaterEqual(ratio, 4.5)
                print(f"{filename}: ivory realistic h3 = {ratio:.2f}:1")

    def test_named_strip_and_ivory_panel_contrast_and_layout_rules(self):
        self.assertEqual(len(build.LOGOS), 28)
        self.assertEqual(build.LOGOS[-4:], [("make", "Make"), ("langchain", "LangChain"),
                                          ("alibabacloud", "Alibaba Cloud"), ("semrush", "Semrush")])
        self.assertEqual(build.check_served_html(), [])
        for ink, ground in (("#555B87", "#FBF9F5"), ("#CBBE9A", "#0B0B17")):
            self.assertGreaterEqual(contrast(ink, ground), 4.5)
        for ink in ("#25294A", "#555B87", "#1F5F5B", "#3F4FF0"):
            self.assertGreaterEqual(contrast(ink, "#FBF9F5"), 4.5)
        css = (ROOT / "src/site.css").read_text()
        strip = re.search(r"/\* logo-strip:start \*/(.*?)/\* logo-strip:end \*/", css, re.S)[1]
        self.assertIn("translateX(-50%)", strip)
        self.assertIn(".logo-strip:focus-within .logo-scroll", strip)
        self.assertIn(".logo-strip-idle .logo-scroll", strip)
        self.assertIn("height: 43px", strip)
        parsed_rules = list(rules(css))
        self.assertFalse(any('[data-logo="utaustin"]' in selector for selector, _, _ in parsed_rules))
        default = {selector: body for selector, body, context in parsed_rules if not context}
        self.assertIn("width: 30px; height: 30px", default['.logo-row svg'])
        self.assertIn("width: 25px; height: 25px", default['.logo-item[data-logo="microsoft"] svg'])
        self.assertIn("width: 200px", default['.logo-item'])
        self.assertIn("width: 160px; font: 400 22px/37.4px", default['.logo-name'])
        self.assertNotIn("nowrap", default['.logo-name'])
        self.assertIn("width: 44px; height: 44px", default['.logo-toggle'])
        stacked = {selector: body for selector, body, context in parsed_rules if context == ("@media (max-width: 619.98px)",)}
        self.assertIn("flex-direction: column", stacked['.logo-item'])
        self.assertIn("width: 112px", stacked['.logo-item'])
        self.assertIn("width: 25px; height: 25px", stacked['.logo-row svg'])
        self.assertIn("font-size: 15px; line-height: 25.5px", stacked['.logo-name'])
        reduced = {selector: body for selector, body, context in parsed_rules
                   if context == ("@media (prefers-reduced-motion: reduce)",)}
        self.assertIn("animation: none", reduced[".logo-scroll"])
        self.assertIn("mask-image: none", reduced[".logo-clip"])
        self.assertIn("display: none", reduced['.logo-row[aria-hidden="true"]'])
        phone = {selector: body for selector, body, context in parsed_rules
                 if context == ("@media (max-width: 619.98px) and (prefers-reduced-motion: reduce)",)}
        self.assertIn("width: 22px; height: 22px", phone['.logo-item[data-logo="microsoft"] svg'])
        self.assertIn("animation: none", phone['.logo-scroll, .logo-ready .logo-scroll'])
        self.assertIn("overflow-x: auto", phone['.logo-clip, .logo-ready .logo-clip'])
        self.assertIn("scroll-snap-type: x mandatory", phone['.logo-clip, .logo-ready .logo-clip'])
        self.assertIn("display: none", phone['.logo-row[aria-hidden="true"], .logo-ready .logo-toggle'])
        self.assertIn("flex-wrap: nowrap", phone['.logo-row, .logo-ready .logo-row, .logo-strip:not(.logo-ready) .logo-row'])

    def test_additional_logos_are_colourless_paths_with_cutouts(self):
        ns = '{http://www.w3.org/2000/svg}'
        sprite = ET.parse(ROOT / 'assets/logos.svg').getroot()
        for slug in ('utaustin', 'openai', 'microsoft', 'salesforce'):
            svg = sprite.find(f'{ns}symbol[@id="logo-{slug}"]')
            self.assertIsNotNone(svg)
            self.assertIn('viewBox', svg.attrib)
            self.assertTrue(list(svg))
            self.assertTrue(all(node.tag == ns + 'path' for node in svg))
            for node in svg.iter():
                self.assertTrue(set(node.attrib) <= {'id', 'viewBox', 'd', 'fill-rule'}, (slug, node.attrib))
            if slug in ('utaustin', 'salesforce'):
                self.assertEqual(len(svg), 1)
                self.assertEqual(svg[0].get('fill-rule'), 'evenodd')
                self.assertGreater(len(re.findall('[Mm]', svg[0].get('d'))), 4)
            if slug == 'utaustin':
                self.assertLess(float(svg.get('viewBox').split()[2]), 61)
            if slug == 'microsoft':
                self.assertEqual(len(svg), 4)

    def test_logo_sprite_preserves_geometry_and_all_page_references(self):
        ns = '{http://www.w3.org/2000/svg}'
        sprite_path = ROOT / 'assets/logos.svg'
        source = sprite_path.read_text()
        sprite = ET.fromstring(source)
        self.assertEqual(sprite.tag, ns + 'svg')
        self.assertEqual(sprite.attrib, {})
        self.assertEqual(len(sprite), 28)
        self.assertNotIn('<!--', source)
        symbols = {node.get('id'): node for node in sprite}
        self.assertEqual(set(symbols), {'logo-' + slug for slug, _ in build.LOGOS})
        for slug, _ in build.LOGOS:
            symbol = symbols['logo-' + slug]
            original = ET.parse(ROOT / 'assets/logos' / (slug + '.svg')).getroot()
            self.assertEqual(symbol.tag, ns + 'symbol')
            self.assertEqual(symbol.attrib, {'id': 'logo-' + slug, 'viewBox': original.get('viewBox')})
            paths = [node for node in original if node.tag == ns + 'path']
            self.assertTrue(paths, slug)
            self.assertEqual([node.tag for node in symbol], [ns + 'path'] * len(paths))
            self.assertEqual([node.attrib for node in symbol], [node.attrib for node in paths])
            for node in symbol:
                self.assertTrue(set(node.attrib) <= {'d', 'fill-rule'}, (slug, node.attrib))
        for path in served_html():
            page = MotionPage(path.read_text())
            strips = page.with_class('logo-strip')
            strip_ids = [strip['attrs'].get('id') for strip in strips]
            about = path.relative_to(ROOT).as_posix() in ('quien-esta-detras.html', 'en/about.html')
            self.assertEqual(strip_ids.count('work-with'), 1, path)
            self.assertEqual(strip_ids.count('certifications'), 1 if about else 0, path)
            self.assertEqual(len(strips), 2 if about else 1, path)
            for strip in strips:
                logos = build.CERTIFICATION_LOGOS if strip['attrs']['id'] == 'certifications' else build.VENDOR_LOGOS
                rows = [row for row in page.with_class('logo-row') if strip in row['parents']]
                self.assertFalse(any(node['tag'] == 'path' and any(row in node['parents'] for row in rows)
                                     for node in page.nodes), path)
                uses = [node for node in page.nodes if node['tag'] == 'use' and strip in node['parents']]
                self.assertEqual(len(uses), 2 * len(logos), path)
                for use, (slug, _) in zip(uses, logos * 2):
                    href = urlsplit(use['attrs']['href'])
                    self.assertEqual((path.parent / href.path).resolve(), sprite_path, path)
                    self.assertEqual(href.fragment, 'logo-' + slug, path)
                    self.assertIn(href.fragment, symbols, path)
                    svg = use['parents'][-1]
                    self.assertEqual(svg['tag'], 'svg')
                    self.assertEqual(svg['attrs'], {'viewbox': symbols[href.fragment].get('viewBox'),
                                                   'aria-hidden': 'true', 'focusable': 'false', 'fill': 'currentColor'})

    def test_shared_paragraph_styles_and_local_note_contrast(self):
        css = (ROOT / "src/site.css").read_text()
        shared = re.search(r"/\* paragraph-system:start \*/(.*?)/\* paragraph-system:end \*/", css, re.S)[1].strip()
        for name in ("lead", "body", "list", "note", "source"):
            rule = next(body for selector, body, _ in rules(shared) if ".text-" + name in selector)
            for declaration in ("font-size:", "font-weight:", "line-height: var(--lh-read, 1.7)", "color:", "max-width: 66ch"):
                self.assertIn(declaration, rule)
        for filename in ("404.html", "solicitud.html", "en/request.html", "cuestionario-clickfocus.html", "questionnaire-joe-sampson.html"):
            source = (ROOT / filename).read_text()
            self.assertEqual(re.search(r'<style id="paragraph-system">\s*(.*?)\s*</style>', source, re.S)[1], shared)
        # The ivory result and dark intake covers retain their local readable inks.
        realistic = next(body for selector, body, _ in rules(css) if selector == ".estimate.estimate-ivory")
        self.assertIn("--ink-2: #555B87", realistic)
        self.assertGreaterEqual(contrast("#FBF9F5", "#1F5F5B"), 4.5)
        self.assertGreaterEqual(contrast("#CBBE9A", "#0B0B17"), 4.5)

    def test_home_checklist_moves_into_faq_without_pdf(self):
        for filename in ("index.html", "en/index.html"):
            source = (ROOT / filename).read_text()
            page = MotionPage(source)
            details = next(n for n in page.nodes if n["tag"] == "details" and n["attrs"].get("id") == "lista")
            links = [n for n in page.nodes if n["tag"] == "a" and details in n["parents"]]
            self.assertEqual(len(links), 1)
            self.assertIn("ai-vendor-checklist" if filename.startswith("en/") else "lista-de-verificacion", links[0]["attrs"]["href"])
            self.assertNotRegex(source, r'href="[^"]+\.pdf')
            self.assertEqual(len(page.with_class("tag")), 9)
            self.assertEqual(len([n for n in page.nodes if "data-tag-copy" in n["attrs"]]), 9)
        css = (ROOT / "assets/site.css").read_text()
        self.assertRegex(css, r'\.slider, \.lever, \.department-lever, \.department-card\s*\{\s*touch-action: pan-y')

    def test_served_pages_do_not_use_the_retired_product_names(self):
        ruled = "En inglés, a este papel se le llama fractional Chief AI Officer."
        for path in served_html():
            self.assertNotRegex(path.read_text().replace(ruled, ""), re.compile(
                r"Dirección de IA a tiempo parcial|Fractional AI leadership|fractional Chief AI Officer", re.I),
                path.relative_to(ROOT).as_posix())

    def test_product_introduction_allowance_stops_at_approved_text(self):
        pages = build.load_pages(None)
        product = next(page for page in pages if page["meta"]["output"] == "caio.html")
        block = next(block for block in product["blocks"] if block["options"].get("id") == "direccion")
        prose = [item for item in block["items"] if item["type"] == "para"]
        prose[0]["text"] += " palabra" * (168 - sum(build.words(item["text"]) for item in prose))
        problems, _ = build.check_site(pages)
        self.assertTrue(any(problem.rule == "fold-long-material" and
                            "168 words of running text; the most is 167" in problem.message
                            for problem in problems))
        self.assertEqual(build.LONG_LIMITS["prose_words"], 150)

    def test_relative_links_resolve_on_every_served_root_and_english_page(self):
        for path in served_html():
            if path.parent not in (ROOT, ROOT / "en"):
                continue
            for _, attrs in Page(path.read_text()).nodes:
                for attribute in ("href", "src"):
                    value = attrs.get(attribute, "")
                    if not value or value.startswith(("#", "/")) or urlsplit(value).scheme in ("http", "https", "mailto", "tel", "data"):
                        continue
                    relative = unquote(urlsplit(value).path)
                    target = path.parent / relative
                    self.assertTrue(target.is_file() or target.is_dir() or Path(str(target) + ".html").is_file(),
                                    f"{path.relative_to(ROOT)}: unresolved {attribute}")

    def test_added_closing_blocks_and_checklist_button(self):
        home = MotionPage((ROOT / "index.html").read_text())
        agenda = next(n for n in home.nodes if n["attrs"].get("id") == "agenda")
        for filename, note_id in (("quien-esta-detras.html", "b10"), ("lista-de-verificacion.html", "b11")):
            page = MotionPage((ROOT / filename).read_text())
            close = next(n for n in page.nodes if n["attrs"].get("id") == "agenda")
            note = next(n for n in page.nodes if n["attrs"].get("id") == note_id)
            self.assertLess(page.nodes.index(close), page.nodes.index(note))
            heading = next(n for n in page.nodes if n["tag"] == "h2" and close in n["parents"])
            self.assertEqual(heading["text"], "Siguiente paso")
            self.assertIn("Hablemos del proceso que más horas le cuesta a tu equipo.", close["text"])
            for cls in ("art-gears", "cover-mark", "cta"):
                self.assertEqual(len([n for n in page.with_class(cls) if close in n["parents"]]), 1)
        page = MotionPage((ROOT / "lista-de-verificacion.html").read_text())
        download = page.with_class("file")[0]
        self.assertIn("cta", download["attrs"]["class"].split())
        self.assertIn("download", download["attrs"])
        self.assertEqual(download["attrs"]["href"], "ophiasoul-lista-de-verificacion.pdf")
        self.assertEqual(download["text"], "Descargar PDF")
        self.assertFalse(any(download in n["parents"] and n["tag"] == "img" for n in page.nodes))
        page = MotionPage((ROOT / "en/ai-vendor-checklist.html").read_text())
        download = page.with_class("file")[0]
        self.assertIn("cta", download["attrs"]["class"].split())
        self.assertIn("download", download["attrs"])
        self.assertEqual(download["attrs"]["href"], "../ophiasoul-ai-vendor-checklist.pdf")
        self.assertEqual(download["text"], "Download PDF")
        self.assertFalse(any(download in n["parents"] and n["tag"] == "img" for n in page.nodes))

    def test_path_fallback_starts_at_month_twelve_on_both_horizons(self):
        for lang in ("es", "en"):
            dataset = build.load_calculator_data(lang)
            company = dataset["companies"]["mid"]
            totals = build.calculator_totals(company["people"], company["costPerHour"], dataset)
            for horizon in (18, 24):
                with self.subTest(lang=lang, horizon=horizon):
                    source = build.render_calculator_path(dataset, totals, horizon)
                    expected = build.calculator_path_readout(dataset, 12, totals["savedHours"], totals["savedValue"])
                    self.assertTrue(f'<div id="path-readout" class="path-readout">{expected}</div>' in source)
                    nodes = {a["id"]: a for _, a in Page(source).nodes if "id" in a}
                    self.assertEqual(nodes["path-marker"]["style"],
                                     f'left:{(10 + 220 * 12 / horizon) / 240 * 100:.2f}%;'
                                     f'top:{(140 - 120 * totals["savedHours"] / totals["technicalHours"]) / 160 * 100:.2f}%')
                    self.assertTrue(nodes["path-curve"]["d"].endswith("230,20.00"))

    def test_only_home_and_product_language_pairs_are_indexed(self):
        expected = {"index.html", "caio.html", "en/index.html", "en/caio.html"}
        indexed = set()
        for path in served_html():
            relative = path.relative_to(ROOT).as_posix()
            parsed = Page(path.read_text())
            robots = [a.get("content", "").lower() for a in parsed.elements("meta")
                      if a.get("name", "").lower() == "robots"]
            if any("noindex" in re.split(r"[\s,]+", content) for content in robots):
                self.assertNotIn(relative, expected, relative)
                continue
            indexed.add(relative)
            self.assertIn(relative, expected, relative)
            spanish = relative.removeprefix("en/")
            english = "en/" + spanish
            links = parsed.elements("link")
            alternates = [a for a in links if a.get("rel") == "alternate" and "hreflang" in a]
            self.assertEqual(len(alternates), 3, relative)
            self.assertEqual({a["hreflang"]: a["href"] for a in alternates}, {
                "es": build.page_url(spanish), "en": build.page_url(english),
                "x-default": build.page_url(spanish),
            }, relative)
            self.assertEqual([a["href"] for a in links if a.get("rel") == "canonical"],
                             [build.page_url(relative)], relative)
        self.assertEqual(indexed, expected)

    def test_heading_keys_exist_only_in_home_hero_h1s(self):
        found = []
        for path in served_html():
            relative = path.relative_to(ROOT).as_posix()
            parsed = MotionPage(path.read_text())
            for node in parsed.with_class("key"):
                headings = [parent for parent in node["parents"] if re.fullmatch(r"h[1-6]", parent["tag"])]
                if not headings:
                    continue
                self.assertEqual([h["tag"] for h in headings], ["h1"], relative)
                self.assertTrue(any(parent["tag"] == "section" and
                                    "cover" in parent["attrs"].get("class", "").split()
                                    for parent in headings[0]["parents"]), relative)
                found.append(relative)
        self.assertEqual(sorted(found), ["en/index.html", "index.html"])
        for name in ("solicitud.html", "en/request.html", "cuestionario-clickfocus.html", "questionnaire-joe-sampson.html"):
            styles = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", (ROOT / name).read_text(), re.S))
            for selector, body, _ in rules(styles):
                if "h1 span" in selector:
                    self.assertRegex(body, r"color:\s*var\(--head\)\s*(?:;|$)", name)

    def test_first_paint_header_has_hero_clearance(self):
        parsed_rules = list(rules((ROOT / "assets/site.css").read_text()))
        for selector, context in (
            ('html:not(.header-ready) .bar', ()),
            ('.bar', ('@media (prefers-reduced-motion: reduce)',)),
        ):
            body = next(body for sel, body, ctx in parsed_rules if sel == selector and ctx == context)
            self.assertIn('margin-bottom: 0;', body)
        for selector, context in (
            ('html:not(.header-ready) .slide.cover', ()),
            ('.slide.cover', ('@media (prefers-reduced-motion: reduce)',)),
        ):
            body = next(body for sel, body, ctx in parsed_rules if sel == selector and ctx == context)
            self.assertIn('padding-top: max(24px, 8vh);', body)
        for layout, padding in (
            ('screens', 'max(calc(var(--bar-h) + 16px), clamp(48px, 8vh, 96px))'),
            ('document', 'calc(var(--bar-h) + 16px)'),
        ):
            selector = f'html.header-ready[data-layout="{layout}"] .slide.cover'
            body = next(body for sel, body, ctx in parsed_rules
                        if sel == selector and ctx == ('@media screen and (prefers-reduced-motion: no-preference)',))
            self.assertIn(f'padding-top: {padding};', body)
            self.assertNotIn('bar-on', selector)

    def test_built_contrasts_and_home_actions(self):
        forbidden = ('Auditoría', 'auditamos', '>Audit<', 'evidence-review-card')
        for path in list(ROOT.glob('*.html')) + list((ROOT / 'en').glob('*.html')) + list((ROOT / 'preview').rglob('*.html')):
            source = path.read_text()
            self.assertTrue(all(word not in source for word in forbidden), path)
        for lang in ('', 'en/'):
            for prefix in ('', 'preview/light/', 'preview/dark/', 'preview/mix/'):
                source = (ROOT / prefix / lang / 'index.html').read_text()
                for section in ('b01', 'agenda'):
                    body = source.split(f'id="{section}"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual(len([a for a in Page(body).elements('a') if 'cta' in a.get('class', '').split()]), 1)
                cards = re.search(r'<div class="tagpanel".*?</section>', source, re.S)[0]
                self.assertEqual(cards.count("data-tag-copy="), 9)
                self.assertNotRegex(cards, r'<(?:input|button|img|svg)\b')
                self.assertIn('Every action verified against evidence.' if lang else 'Cada acción se verifica con evidencia.', cards)
                self.assertNotIn('review-evidence', source)
                self.assertNotIn('evidence-card', source)

    def test_home_and_product_have_distinct_jobs_and_package_cards(self):
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for lang in ("", "en/"):
                home = (ROOT / prefix / lang / "index.html").read_text()
                product = (ROOT / prefix / lang / "caio.html").read_text()
                home_sections = [a["id"] for a in Page(home).elements("section")]
                product_sections = [a["id"] for a in Page(product).elements("section")]
                self.assertEqual(home_sections, ["b01", "work-with", "personas", "recorrido", "nosotros", "paquetes", "preguntas", "agenda"])
                self.assertEqual(product_sections, ["b01", "partida", "direccion", "calc", "paquetes", "recorrido", "nombre", "agenda", "work-with"])
                # Package names are card headings required on both pages.
                home_section_headings = {n["text"] for n in MotionPage(home).nodes if n["tag"] in ("h1", "h2")}
                product_section_headings = {n["text"] for n in MotionPage(product).nodes if n["tag"] in ("h1", "h2")}
                self.assertEqual(home_section_headings & product_section_headings, {"What we work with" if lang else "Con qué trabajamos"})
                for source in (home, product):
                    cards = re.findall(r'<article class="package-card float-card">(.*?)</article>', source, re.S)
                    self.assertEqual(len(cards), 3)
                    for i, card in enumerate(cards):
                        self.assertEqual(len(Page(card).elements("h3")), 1)
                        buttons = [a for a in Page(card).elements("a") if "cta" in a.get("class", "").split()]
                        self.assertEqual(len(buttons), 1)
                        labels = (["AI Operating Blueprint USD 7,500", "AI Operating Leadership USD 17,000/month", "Request a quote"]
                                  if lang else ["Anteproyecto $138,750", "Dirección Operativa $314,500/mes", "Cotizar"])
                        self.assertEqual(next(n["text"] for n in MotionPage(card).nodes if n["tag"] == "a"), labels[i])
                        self.assertEqual(buttons[0]["class"], "cta cta-outline package-button")
                guarantee = "If, for reasons on our side," if lang else "Si por causas nuestras"
                self.assertNotIn(guarantee, product.split('id="recorrido"', 1)[1].split("</section>", 1)[0])
                self.assertIn(guarantee, product.split('id="paquetes"', 1)[1].split("</section>", 1)[0])
                self.assertNotIn(guarantee, product.split('id="agenda"', 1)[1].split("</section>", 1)[0])
                self.assertNotIn("60 days later" if lang else "60 días después", product)
                self.assertNotIn("By mid-sized we mean" if lang else "Por empresa mediana entendemos",
                                 " ".join(n["text"] for n in MotionPage(product).nodes if n["tag"] == "p"))
                self.assertIn("USD 5 million to 100 million in annual revenue." if lang else "Ventas de MXN 95 a 1,900 millones al año.", product.split('id="calc"', 1)[1].split("</section>", 1)[0])
                self.assertIn(build.company_sizes("en" if lang else "es"), html.unescape(home))
                self.assertIn("Jaime, as your part-time head of AI" if lang else "Jaime dirige contigo el programa de IA a tiempo parcial.", product)
                if lang:
                    self.assertRegex(home, r'<a href="about(?:\.html)?">Meet Jaime</a>')

    def test_biography_keeps_the_ruled_facts_and_one_ranking_reference(self):
        source = (ROOT / "quien-esta-detras.html").read_text()
        page = MotionPage(source)
        text = " ".join(node["text"] for node in page.nodes if node["tag"] in ("p", "span", "li", "h2"))
        # James's round 18 text with his round 19 picks applied (fix-list answers and Codex review, 2026-12-16T18:00Z).
        for sentence in (
            "Programa desde niño, estudió ciencias de la computación y dirigió operaciones industriales globales y de servicios multimillonarias. En 2025 terminó un posgrado en inteligencia artificial y aprendizaje automático en la Universidad de Texas en Austin, donde empezó sus estudios en 1996.",
            "Estudió Ciencias de la Computación en la Universidad de Texas en Austin, con especialidad secundaria en Sistemas de Información Directiva. Como estudiante mexicano pagó la colegiatura de extranjero trabajando como tutor y mesero para costearla.",
            "Volvió a la universidad para especializarse en inteligencia artificial y aprendizaje automático; terminó el posgrado en 2025.",
            "Quince años operando su propia empresa.",
            "En 2007 Jaime fundó un centro de negocios y lo dirigió hasta finales de 2021, cuando lo cerró para prepararse y crear plataformas digitales.",
            "Atendió a más de 1,000 empresas, y entre sus inquilinos estuvieron las armadoras globales más prestigiosas de Estados Unidos, Asia y Europa.",
            "Él mismo construyó el sistema telefónico que usaban a diario más de 300 personas desde sus móviles.",
            "En 2024, después de décadas dirigiendo operaciones, Jaime volvió a la Universidad de Texas en Austin, donde había estudiado —y que Forbes ha nombrado tres años seguidos (2024 a 2026) entre las “nuevas Ivy” de Estados Unidos— para cursar un posgrado en inteligencia artificial y aprendizaje automático aplicados a los negocios.",
            "Estudios en Ciencias de la Computación, con especialidad secundaria en Sistemas de Información Directiva, Universidad de Texas en Austin, 1996 a 2001.",
            "Posgrado en Inteligencia Artificial y Aprendizaje Automático para Aplicaciones de Negocio, Universidad de Texas en Austin, 2024 a 2025.",
            "Más de 350 certificados e insignias en inteligencia artificial y tecnología a la fecha, de más de 25 empresas e instituciones líderes.",
            "En 2026, más de 350 certificados e insignias de IA y tecnología, de más de 25 emisores, entre ellos Anthropic, OpenAI, Microsoft, Google, NVIDIA y Salesforce.",
        ):
            self.assertIn(sentence, text)
        self.assertNotRegex(source, r"Licenciatura|Ivy League|Public Ivy|pública")
        self.assertEqual(sum(path.read_text().count("nuevas Ivy") for path in served_html()), 1)
        self.assertFalse((ROOT / "en/quien-esta-detras.html").exists())

    def test_checklist_answers_and_footer_taglines(self):
        source = (ROOT / "lista-de-verificacion.html").read_text()
        self.assertEqual(source.count('class="checklist-answer"'), 15)
        self.assertEqual(source.count('class="small checklist-legend"'), 1)
        self.assertEqual(source.count('class="check-icon"'), 16)
        self.assertNotIn("Una buena respuesta", source)
        self.assertGreaterEqual(contrast("#25294A", "#F3EFE9"), 4.5)
        for path in served_html():
            source = path.read_text()
            lang = re.search(r'<html[^>]*lang="([^"]+)"', source)[1]
            expected = "Your time is yours again. Be there for your loved ones." if lang == "en" else "Tu tiempo vuelve a ser tuyo.  Para estar presente con tu gente."  # double space as James typed it
            self.assertEqual(source.count(expected), 1, path)
            self.assertIn('class="text-note foot-tagline"', source, path)
            self.assertNotRegex(source, r">(?:Agendar(?: llamada)?|Book(?: a call)?)<")

    def test_editorial_assets_match_comment_free_served_copies(self):
        for path, expected in build.planned_assets().items():
            self.assertEqual(path.read_text(), expected)
        self.assertEqual(build.check_served_assets({}), [])

    def test_comment_tokenizer_preserves_literals_and_line_boundaries(self):
        css = 'a { content: "/* literal */"; } /* remove */'
        self.assertEqual(build.strip_comments(css), 'a { content: "/* literal */"; }  ')
        js = r'''const url = "https://example.invalid/*literal*/";
const re = /https?:\/\/[^/*]+[/*]/g; // remove
const ratio = 12 / 3 / 2; /* remove */
const template = `// literal ${`/* nested */ ${"}"}`} tail`;
function f() { return /* keep newline
*/ /a\/\/*b/; }
if (true) /a\/\/b/.test(url); // remove'''
        stripped = build.strip_comments(js, True)
        self.assertNotIn('remove', stripped)
        self.assertIn('"https://example.invalid/*literal*/"', stripped)
        self.assertIn(r'/https?:\/\/[^/*]+[/*]/g', stripped)
        self.assertIn('12 / 3 / 2', stripped)
        self.assertIn('`// literal ${`/* nested */ ${"}"}`} tail`', stripped)
        self.assertEqual(stripped.count('\n'), js.count('\n'))
        self.assertEqual(build.strip_comments(stripped, True), stripped)
        for source in (
            r'const value = function () {} / 2; /* remove */',
            r'const value = (() => {}) / 2; /* remove */',
            r'const value = {a: 1} / 2; /* remove */',
            r'function f() {} /a\/\/b/.test("a//b"); // remove',
            r'if (true) {} /a\/\/*b/.test("a//*b"); // remove',
        ):
            with self.subTest(source=source):
                stripped = build.strip_comments(source, True)
                self.assertNotIn('remove', stripped)
                self.assertEqual(build.strip_comments(stripped, True), stripped)

    def test_asset_guard_rejects_comments_and_internal_codes(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            assets = Path(folder)
            for subfolder in ("logos", "vendor"):
                (assets / subfolder).mkdir()
                (assets / subfolder / "NOTICE.txt").write_text("Fixture notice")
            for name, source in (
                ('extra.css', '/* private note */ a {}'),
                ('extra.js', 'const a = 1; // private note'),
                ('extra.js', 'const label = "GR-123";'),
                *(('extra.js', f'const a = "{name} said";') for name in build.PRIVATE_NAMES),
            ):
                path = assets / name
                path.write_text(source)
                with patch.object(build, 'ASSETS', assets):
                    self.assertTrue(build.check_served_assets({}))
                path.unlink()
            (assets / 'extra.js').write_text('const a = "summary";')
            with patch.object(build, 'ASSETS', assets):
                self.assertEqual(build.check_served_assets({}), [])

    def test_check_mode_rejects_stale_assets(self):
        # Replace only the expected output in memory; do not mutate served files.
        outputs = build.planned_assets()
        for path in outputs:
            stale = dict(outputs)
            stale[path] += '\n'
            with patch.object(build, 'planned_assets', return_value=stale), patch('sys.stdout'), patch('sys.stderr'):
                self.assertEqual(build.main(['--check']), 1)

    def test_check_mode_rejects_internal_codes_only_in_served_html(self):
        self.assertEqual(build.check_served_html(), [])
        for folder, excluded in ((ROOT, False), (ROOT / 'tools', True)):
            with tempfile.TemporaryDirectory(dir=folder) as temporary:
                path = Path(temporary) / 'internal-code.html'
                path.write_text('<!-- GR-123 -->', encoding='utf-8')
                with patch('sys.stdout'), patch('sys.stderr') as stderr:
                    self.assertEqual(build.main(['--check']), 0 if excluded else 1)
                if not excluded:
                    self.assertIn(path.relative_to(ROOT).as_posix(), str(stderr.write.call_args_list))
        self.assertEqual(build.check_served_html(), [])

    def test_text_artwork_reservation_is_bounded(self):
        parsed_rules = list(rules((ROOT / 'assets/site.css').read_text()))
        body = next(body for selector, body, _ in parsed_rules
                    if selector == '.slide.layered:not(.cover):not(.calculator):not(.close)')
        self.assertIn('--ml-w: 112px;', body)
        self.assertIn('--ml-lift: 32px;', body)
        self.assertLessEqual(112 * .96 + 8 + 32, 160)
        for lang in ('', 'en/'):
            for name, section in (('home', 'personas'), ('home', 'preguntas')):
                page = build.parse_page(ROOT / 'content' / lang / (name + '.md'))
                block = next(b for b in page['blocks'] if b['options'].get('id') == section)
                self.assertEqual(block['options'].get('layout'), 'stack')

    def test_all_screen_sections_have_the_same_explicit_map_in_every_theme(self):
        for page in build.load_pages(None):
            expected = {
                block["options"].get("id") or f'b{block["number"]}':
                "2" if block["kind"] == "calculator" else "1"
                for block in page["blocks"] if block["kind"] in ("cover", "calculator", "close")
            }
            for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
                with self.subTest(page=prefix + page["meta"]["output"]):
                    parsed = Page((ROOT / (prefix + page["meta"]["output"])).read_text())
                    sections = parsed.elements("section")
                    if page["meta"]["layout"] == "screens":
                        self.assertEqual({s["id"]: s["data-screens"] for s in sections if "data-screens" in s}, expected)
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

    def test_home_icons_use_exact_lucide_geometry_and_complete_rest_states(self):
        # Frozen Lucide 0.460.0 inner markup from the brief, before pathLength injection.
        expected = {'file-search': '022aa082113ae9a575a71d8ce2d136fa3baa8c486adc730983129d979347ca23', 'files': 'e591f23bfb6fb08c6c2e106a83d5f1bc6ac17b5a8e39aaab15a2ae4900349edc', 'filter': 'ccf914f29b3cf0f1f535e8e19f602f45552b462e4ea3fd1a12415f57ae9f63cb', 'box': '15230af2069a5e04bb809a3d789ae4fe5e626293331fa5b369f80b3c47c096bf', 'square-terminal': 'c7f291469b5149916d225747e886e2566c9a202ad36bee14526f0f514a9ae5db', 'folder-lock': '02c357ee60c3a7d840e55510a62107cd30b6525954e1daba0c71e4c440a4d59b', 'network': '54fab09183cd9531d9802213a09b6b9304ac3bfb088feee7d8d15a9421b67e44', 'zap': '070720212809b90fccb947cc663d53c8b3f8a988299c408f692bfaf5c2602cb4', 'scale': 'ec113ff6d43bf04cf95065b7d3e17c3c368f4293075f6f27dafc0890047e2695', 'timer-reset': '0ef0dc90a64fa8dba9cdb78c0cf465ab8d30d2f806d2717a7debb63c59d878de', 'workflow': '6651f1f24d41fb8e0ba04f34916e2a3e959c98c12f96842157e1f4ff128849e9', 'badge-check': '45ceae65b870755bc6e827d82c9f044e2ce14e84d869f3356df16d757cc038cc', 'drafting-compass': '6ff927d35a3ec75451152527904882f3c11d905edde0264378b2ef6d3c70c9ab', 'hammer': '23df249ff8d11cf060e9525ea6a480f05059cdeabff0689dc38989f99af541a6', 'circle-check': '8d2b658a3e1e98cce45cc6b10864b276d62bc5d908648e1434dd79c6fb82fb71'}
        tile_names = ('file-search', 'files', 'filter', 'box', 'square-terminal', 'folder-lock', 'network', 'zap', 'scale')
        outcome_names = ('timer-reset', 'workflow', 'badge-check')
        phase_names = ('drafting-compass', 'hammer', 'circle-check')
        for prefix in ('', 'preview/light/', 'preview/dark/', 'preview/mix/'):
            drawings = []
            for language in ('', 'en/'):
                source = (ROOT / prefix / language / 'index.html').read_text()
                page = MotionPage(source)
                icons = page.with_class('capability-icon') + page.with_class('outcome-icon') + page.with_class('phase-icon')
                self.assertEqual(len(icons), 15)
                self.assertEqual(len(page.with_class('phase-icon-box')), 3)
                for icon, name in zip(icons, tile_names + outcome_names + phase_names):
                    self.assertEqual(icon['attrs'], {
                        'class': icon['attrs']['class'], 'viewbox': '0 0 24 24', 'fill': 'none',
                        'stroke': 'currentColor', 'stroke-width': '0.75' if name in outcome_names else '1.5', 'stroke-linecap': 'round',
                        'stroke-linejoin': 'round', 'aria-hidden': 'true', 'focusable': 'false',
                    })
                    children = [n for n in page.nodes if icon in n['parents']]
                    self.assertTrue(children)
                    self.assertTrue(all(n['tag'] in ('path', 'circle', 'rect', 'line', 'polygon') for n in children))
                    self.assertTrue(all(n['attrs'].get('pathlength') == '1' for n in children))
                    geometry = [(n['tag'], {k: v for k, v in n['attrs'].items() if k != 'pathlength'}) for n in children]
                    digest = hashlib.sha256(repr(geometry).encode()).hexdigest()
                    self.assertEqual(digest, expected[name], name)
                for button, name in zip(page.with_class('tag'), tile_names):
                    self.assertEqual(button['attrs']['data-tag'], str(tile_names.index(name)))
                for subject in ('fill', 'accent', 'ink', 'cut', 'sweep', 'pages', 'drop', 'lid', 'cursor',
                                'shackle', 'node', 'bolt', 'scale', 'hand', 'check', 'stamp'):
                    self.assertFalse(page.with_class('icon-' + subject), subject)
                self.assertFalse(page.with_class('demo'))
                drawings.append(re.findall(r'<svg class="(?:capability-icon|outcome-icon[^\"]*|phase-icon)".*?</svg>', source, re.S))
            self.assertEqual(drawings[0], drawings[1])

    def test_home_icons_draw_once_with_fade_and_no_hover_motion(self):
        css = (ROOT / 'src/site.css').read_text()
        parsed = list(rules(css))
        animated = [(selector, body, context) for selector, body, context in parsed
                    if '.icons-enter' in selector and 'animation' in body]
        # draw (the strokes, 360 ms), grow (the icon, 420 ms) and the reduced-motion fade (120 ms, shown complete)
        self.assertEqual(len(animated), 3)
        kinds = set()
        for selector, body, context in animated:
            self.assertIn('both', body)
            self.assertNotIn('infinite', body)
            if context == ('@media screen and (prefers-reduced-motion: no-preference)',):
                self.assertIn('calc(var(--icon-order, 0) * var(--icon-stagger))', body)
                if 'icon-draw' in body:
                    self.assertIn('icon-draw 360ms cubic-bezier(0.23, 1, 0.32, 1)', body)
                    self.assertIn(':is(path, circle, rect, line, polygon)', selector)
                    kinds.add('draw')
                else:
                    self.assertIn('icon-grow 420ms cubic-bezier(0.23, 1, 0.32, 1)', body)
                    self.assertNotIn(':is(path', selector)
                    kinds.add('grow')
            else:
                self.assertEqual(context, ('@media screen and (prefers-reduced-motion: reduce)',))
                self.assertIn('icon-fade 120ms linear', body)
                self.assertNotIn('calc(', body)
                kinds.add('fade')
        self.assertEqual(kinds, {'draw', 'grow', 'fade'})
        for selector, body, context in parsed:
            if '.icons-ready' in selector:
                self.assertTrue(any('screen' in c for c in context))
            if '.icons-ready' in selector and ('stroke-dashoffset' in body or 'stroke-dasharray' in body):
                self.assertEqual(context, ('@media screen and (prefers-reduced-motion: no-preference)',))
                self.assertIn('stroke-dasharray: 1 1', body)
                self.assertIn('stroke-dashoffset: 1', body)
            if any(s in selector for s in ('.tag', '.outcome-card', '.home-phases', '.capability-icon', '.outcome-icon', '.phase-icon')):
                self.assertNotIn('vector-effect', body)
                self.assertNotRegex(body, r'(?:^|;)\s*(?:transform|translate|rotate|scale)\s*:')
                self.assertNotRegex(body, r'(?:fill|stroke|color):\s*var\(--link\)')
                if any(s in selector for s in (':hover', ':focus', 'selected', 'aria-pressed')):
                    self.assertNotIn('animation:', body)
        for name, properties in (('icon-draw', {'stroke-dashoffset', 'opacity'}), ('icon-grow', {'opacity', 'scale'}),
                                 ('icon-fade', {'opacity'})):
            frames = re.search(r'@keyframes ' + name + r' \{((?:[^{}]|\{[^{}]*\})*)\}', css)[1]
            self.assertEqual(set(re.findall(r'([\w-]+):', frames)), properties)
            self.assertIn('from {', frames)
            self.assertIn('opacity: 0', frames)
            self.assertIn('to {', frames)
            self.assertIn('opacity: 1', frames)
            if name == 'icon-grow':
                self.assertIn('from { opacity: 0; scale: .96; }', frames)
                self.assertIn('to { opacity: 1; scale: 1; }', frames)
            if name == 'icon-draw':
                self.assertIn('10% { opacity: 1; }', frames)
                self.assertIn('to { stroke-dashoffset: 0; opacity: 1; }', frames)
        screen = {s: b for s, b, c in parsed if c == ('@media screen',)}
        self.assertIn('opacity: 0', next(b for s, b in screen.items() if '.icons-ready' in s))
        self.assertIn('--icon-stagger: 20ms', screen['.tags, .outcome-cards, .home-phases, .travel-steps, .package-cards'])
        phone = {s: b for s, b, c in parsed if c == ('@media screen and (max-width: 619.98px)',)}
        self.assertIn('--icon-stagger: 16ms', phone['.tags, .outcome-cards, .home-phases, .travel-steps, .package-cards'])
        for index in range(1, 9):
            # data-tag stays stable when the floating explanation adds a phone li.
            self.assertTrue(any(f'.tag[data-tag="{index}"]' in s and f'--icon-order: {index}' in b for s, b in screen.items()))
        self.assertLess(8 * 50, 500)
        self.assertLess(8 * 35, 500)
        for removed in ('capability-select', 'icon-stamp', 'icon-sweep', 'icon-fan', 'icon-drip', 'icon-lift',
                        'icon-blink', 'icon-close', 'icon-light', 'icon-flicker', 'icon-tip', 'icon-tick', 'icon-confirm',
                        'hours-return', 'process-run', 'approval-arrive', 'record-write'):
            self.assertNotIn(removed, css)

    def test_home_icon_sizes_and_gold_tokens_preserve_round13_surfaces(self):
        parsed = list(rules((ROOT / 'src/site.css').read_text()))
        default = {s: b for s, b, c in parsed if not c}
        art = default['.outcome-icon, .capability-icon, .phase-icon']
        self.assertIn('color: var(--icon-gold)', art)
        self.assertIn('filter: drop-shadow(0 1px .4px var(--icon-shade)) drop-shadow(0 -.5px .3px var(--icon-tint))', art)
        self.assertIn('width: 112px; height: 112px', default['.outcome-icon'])
        self.assertIn('margin-inline: auto', default['.outcome-icon'])
        phone = {s: b for s, b, c in parsed if c == ('@media screen and (max-width: 619.98px)',)}
        self.assertIn('width: 88px; height: 88px', phone['.outcome-icon'])
        screen = {s: b for s, b, c in parsed if c == ('@media screen',)}
        self.assertIn('width: 48px; height: 48px', screen['.capability-icon'])
        self.assertIn('width: 34px; height: 34px', screen['.phase-icon'])
        self.assertIn('width: 66px; height: 66px', screen['.phase-icon-box'])
        self.assertIn('display: grid', screen['.phase-icon-box'])
        self.assertIn('var(--tile-wash)', screen['.tag'])
        self.assertIn('var(--float-shadow)', screen['.tag:hover, .tag:focus-visible, .tag[aria-pressed="true"]'])
        self.assertIn('width: 40px; height: 40px', next(b for s, b, c in parsed
                      if s == '.capability-icon' and c == ('@media screen and (max-width: 619.98px)',)))
        self.assertFalse(any('display: none' in b for s, b, c in parsed
                             if '.phase-icon-box' in s and any('max-width' in item for item in c)))
        light = next(b for s, b, c in parsed if s == ':root' and not c)
        dark = next(b for s, b, c in parsed if ':root[data-ground="dark"]' in s and c == ('@media screen',))
        light_tokens = dict(re.findall(r'(--[\w-]+):\s*(#[0-9A-Fa-f]{6})', light))
        dark_tokens = dict(light_tokens, **dict(re.findall(r'(--[\w-]+):\s*(#[0-9A-Fa-f]{6})', dark)))
        for body, tokens, tint, blue, ground in ((light, light_tokens, '183, 154, 86', '#3F4FF0', '#FBF9F5'),
                                                 (dark, dark_tokens, '216, 197, 141', '#6B77FF', '#0B0B17')):
            self.assertEqual([tokens[k] for k in ('--icon-gold', '--icon-tint', '--icon-shade')],
                             ['#B79A56', '#D8C58D', '#75602F'])
            self.assertNotIn('--icon-body', body)
            self.assertIn(f'--tile-wash: rgba({tint}, .06)', body)
            self.assertIn(f'--tile-wash-selected: rgba({tint}, .12)', body)
            self.assertGreaterEqual(contrast(blue, ground), 3)
        printed = {s: b for s, b, c in parsed if c == ('@media print',)}
        self.assertIn('display: block', printed['.phase-icon-box'])
        self.assertFalse(any('opacity: 0' in b or 'stroke-dashoffset: 1' in b for s, b in printed.items()
                             if any(k in s for k in ('icon', 'icons-ready', 'icons-enter'))))

    def test_outcome_controls_and_icon_grid_keep_content_without_scripts(self):
        for filename in ("index.html", "en/index.html"):
            source = (ROOT / filename).read_text()
            page = MotionPage(source)
            self.assertEqual(len(page.with_class("outcome-toggle")), 0)
            self.assertEqual(len(page.with_class("outcome-card")), 3)
            self.assertEqual(len(page.with_class("capability-icon")), 9)
            for icon in page.with_class("outcome-icon") + page.with_class("capability-icon"):
                self.assertEqual(icon["attrs"]["aria-hidden"], "true")
                self.assertEqual(icon["attrs"]["stroke-width"],
                                 "0.75" if "outcome-icon" in icon["attrs"]["class"].split() else "1.5")
                self.assertEqual(icon["attrs"]["stroke"], "currentColor")
            original = (ROOT / "content" / ("en/home.md" if filename.startswith("en/") else "home.md")).read_text()
            for card in page.with_class("outcome-card"):
                self.assertIn("float-card", card["attrs"]["class"].split())
                heading = next(n for n in page.nodes if n["tag"] == "h3" and card in n["parents"])
                self.assertIn(heading["text"].strip(), original)
                self.assertFalse(any(n["tag"] == "button" and card in n["parents"] for n in page.nodes))
            for button in page.with_class("tag"):
                self.assertGreaterEqual(len(button['text'].split()), 1)
                self.assertLessEqual(len(button['text'].split()), 3, (filename, button['text']))
            labels = page.with_class('process-labels')
            self.assertEqual(len(labels), 1)
            words = [node['text'] for node in page.nodes if node['tag'] == 'li' and labels[0] in node['parents']]
            self.assertEqual(words, ['intake', 'processing', 'publishing'] if filename.startswith('en/')
                             else ['captura', 'procesamiento', 'publicación'])
            self.assertFalse(any(node['tag'] == 'text' and any('outcome-icon' in parent['attrs'].get('class', '').split()
                                                            for parent in node['parents']) for node in page.nodes))
            calculator_links = 0
            for panel in page.with_class("outcome-panel"):
                self.assertNotIn("hidden", panel["attrs"])
                lines = [n for n in page.nodes if n["tag"] == "p" and panel in n["parents"]]
                self.assertTrue(lines)
                self.assertEqual("".join(n["text"] for n in lines), panel["text"])
                for line in lines:
                    self.assertIn(line["text"].strip(), original)
                    if "outcome-link" in line["attrs"].get("class", "").split():
                        # the secondary calculator link under the «Recupera tiempo» / "Win back time" card
                        self.assertEqual(panel["attrs"]["id"], "outcome-time")
                        anchor = next(n for n in page.nodes if n["tag"] == "a" and line in n["parents"])
                        self.assertTrue(anchor["attrs"]["href"].endswith("caio#calculator") or
                                        anchor["attrs"]["href"].endswith("caio.html#calculator"), anchor["attrs"]["href"])
                        calculator_links += 1
            self.assertEqual(calculator_links, 1, filename)
            for panel in page.nodes:
                if 'data-tag-copy' in panel['attrs']:
                    self.assertNotIn('hidden', panel['attrs'])
                    for line in [node['text'] for node in page.nodes if node['tag'] == 'p' and panel in node['parents']]:
                        self.assertIn(line, original)
            for button in page.with_class('tag'):
                self.assertEqual(button['attrs']['aria-controls'], 'tagpanel')
        css = (ROOT / "src/site.css").read_text()
        self.assertIn(".tag:focus-visible", css)
        self.assertNotIn(".outcome-toggle", css)
        self.assertIn("repeat(2, minmax(0, 1fr))", css)
        declarations = {selector: body for selector, body, context in rules(css) if not context}
        process_labels = declarations['.process-labels']
        self.assertIn('display: flex', process_labels)
        self.assertIn('flex-wrap: wrap', process_labels)
        self.assertIn('justify-content: center', process_labels)
        self.assertIn('gap: 4px 8px', process_labels)
        font_size = re.search(r'font:\s*400\s+([\d.]+)px/', process_labels)
        self.assertIsNotNone(font_size)
        self.assertGreaterEqual(float(font_size[1]), 12)
        self.assertLessEqual(float(font_size[1]), 14)
        self.assertIn('font: inherit', declarations['.process-labels li'])
        self.assertIn('margin: 0;', process_labels)
        self.assertIn('text-align: center', process_labels)
        self.assertIn('overflow-wrap: anywhere', declarations['.process-labels li'])
        phone = {selector: body for selector, body, context in rules(css)
                 if context == ('@media (max-width: 619.98px)',)}
        # phones: nine full-width buttons in one column, the answer right under the selected one
        self.assertIn('grid-template-columns: minmax(0, 1fr)', phone['.tags'])
        for declaration in ('min-height: 56px', 'padding: 16px', 'gap: 12px'):
            self.assertIn(declaration, phone['.tag.float-card'])
        self.assertIn('gap: 12px', declarations['.tags'])
        self.assertIn('grid-column: 1 / -1', phone['.tagpanel-slot'])
        script = (ROOT / 'src/site.js').read_text()
        for code in ("document.createElement('li')", 'selectedTag.parentNode.after(tagSlot)',
                     'tagSlot.appendChild(tagPanel)', 'tagHome.appendChild(tagPanel)',
                     "tagPanel.setAttribute('tabindex', '0')", "phoneTags.addEventListener('change', placeTagPanel)"):
            self.assertIn(code, script)

    def test_hero_content_is_still_and_visible_without_scripts(self):
        css = (ROOT / "assets/site.css").read_text()
        self.assertNotIn("hero-content-enter", css)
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
        self.assertEqual(count, 56)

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
            all_inputs = parsed.elements("input")
            self.assertEqual(len(all_inputs), 46)
            inputs = [control for control in all_inputs if not control.get("id", "").startswith("estimate-")]
            self.assertEqual(len(inputs), 41)
            self.assertTrue(all("disabled" in control for control in inputs))
            self.assertEqual(sum(control.get("type") == "number" for control in inputs), 14)
            self.assertIn(f'data-cur="{currency}"', source)
            nodes = {a["id"]: a for _, a in parsed.nodes if "id" in a}
            for key, exact in (("savedValue", monthly), ("annualValue", yearly),
                               ("savedHours", saved_hours), ("technicalHours", technical_hours)):
                self.assertEqual(nodes["r-" + key]["data-exact"], exact.replace("$", "").replace(",", ""))
                self.assertIn(exact.replace("$", ""), nodes["r-" + key]["aria-label"])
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
            self.assertEqual([a.get("id") for _, a in parsed.nodes if "aria-live" in a], ["estimate-status", "calculator-status"])
            self.assertIn('<dl class="sr-only exact-results">', source)

    def test_every_calculator_control_disables_autocomplete(self):
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for file in ("caio.html", "en/caio.html"):
                with self.subTest(page=prefix + file):
                    source = (ROOT / (prefix + file)).read_text()
                    calculator = source.split('<div class="calc dash sample-calc"', 1)[1].split('<dl class="sr-only exact-results">', 1)[0]
                    parsed = Page(calculator)
                    controls = parsed.elements("input") + parsed.elements("button")
                    self.assertEqual(len(controls), 73)
                    model_controls = [control for control in controls if not re.match(r"^(?:estimate-|choose-|toggle-)", control.get("id", ""))]
                    self.assertEqual(len(model_controls), 55)
                    self.assertTrue(all(control.get("autocomplete") == "off" for control in model_controls))
                    nodes = {control.get("id"): control for control in controls}
                    for key, completion in (("email", "email"), ("first_name", "given-name"), ("last_name", "family-name"), ("company_name", "organization")):
                        self.assertEqual(nodes["estimate-" + key]["autocomplete"], completion)

    def test_calculator_figures_do_not_break_inside_numbers(self):
        css_rules = {selector: body for selector, body, _ in rules((ROOT / "assets/site.css").read_text())}
        for selector in (".headline-stat dd", ".department-readout dd", ".value-bubble input"):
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

    def test_phone_company_options_are_circles_with_visually_hidden_tokens(self):
        parsed_rules = list(rules((ROOT / "assets/site.css").read_text()))
        phone = {selector: body for selector, body, context in parsed_rules
                 if context == ("@media (width < 600px)",)}
        self.assertRegex(phone[".company-option"], r"(?:^|;)\s*aspect-ratio:\s*1\s*;")
        tokens = phone[".company-face .company-tokens"]
        for declaration in ("position: absolute", "width: 1px", "height: 1px", "clip-path: inset(50%)"):
            self.assertIn(declaration, tokens)
        self.assertNotRegex(tokens, r"(?:display:\s*none|visibility:\s*hidden)")
        self.assertIn("font-size: 12px", phone[".company-face b"])
        base = {selector: body for selector, body, context in parsed_rules if not context}
        self.assertIn("repeat(4, minmax(0, 1fr))", base[".company-picker"])
        self.assertIn("display: none", base[".company-selection"])
        self.assertIn("display: flex", phone[".company-selection"])
        self.assertIn("white-space: nowrap", phone[".company-selection"])
        for lang in ("es", "en"):
            dataset = build.load_calculator_data(lang)
            for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
                path = prefix + ("en/" if lang == "en" else "") + "caio.html"
                source = (ROOT / path).read_text()
                self.assertLess(source.index('class="company-picker"'), source.index('class="company-selection"'))
                self.assertLess(source.index('class="company-selection"'), source.index('class="company-summary"'))
                options = source.split('class="company-picker"', 1)[1].split('class="company-selection"', 1)[0]
                for segment in dataset["segments"]:
                    self.assertIn(html.escape(segment["boundary"], quote=True), options)
                selected = next(segment for segment in dataset["segments"] if segment["key"] == "mid")
                self.assertIn(f'id="selected-company-name">{selected["label"]}</span>', source)
                for token in selected["tokens"]:
                    self.assertIn(f'id="selected-company-{token["icon"]}">{html.escape(token["text"])}</span>', source)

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
        for declaration in ("font-size: var(--fs-caption)", "color: var(--ink-2-card)", "white-space: normal"):
            self.assertIn(declaration, css_rules[".metric-label"])
        self.assertIn("white-space: normal", css_rules[".department-readout dt"])
        self.assertNotIn("display: grid", css_rules[".calculator-notes"])
        self.assertNotIn("border-top:", css_rules[".calculator-notes"])
        self.assertIn("padding: 20px", css_rules[".calculator-notes"])
        self.assertIn("text-align: center", css_rules[".calculator-notes"])
        self.assertIn("gap: 20px", css_rules[".calculator-notes > .fold-body"])
        for property_name in ("border-top:", "padding-top:"):
            self.assertNotIn(property_name, css_rules[".starting-figures"])
        for declaration in ("font-size: var(--fs-body)", "text-align: left", "color: var(--ink-2-card)",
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
        self.assertIn("height: 100%", css_rules[".path-plot svg"])
        self.assertIn("12px/14px", css_rules[".path-level"])
        self.assertIn("transform: translateY(calc(-100% - 3px))", css_rules[".path-level"])
        self.assertIn("transform: translateY(3px)", css_rules[".path-level-realistic"])
        self.assertIn("text-align: right", css_rules[".path-level-realistic"])
        self.assertIn("12px/16px", css_rules[".path-ticks"])
        self.assertIn("stroke-width: 2px", css_rules[".path-curve, .path-realistic-line"])
        self.assertIn("stroke-dasharray:", css_rules[".path-realistic-line"])
        self.assertTrue(any(selector == ".path-horizon, .path-marker" and "display: none" in body
                            and context == ("@media print",) for selector, body, context in parsed_rules))

    def test_calculator_uses_dom_order_in_every_media_context(self):
        hooks = set()
        for file in ("caio.html", "en/caio.html"):
            page = MotionPage((ROOT / file).read_text())
            calculator = next(node for node in page.nodes
                              if {"calc", "dash", "sample-calc"} <= set(node["attrs"].get("class", "").split()))
            for node in page.nodes:
                if (node is calculator or any(parent is node for parent in calculator["parents"])
                        or any(parent is calculator for parent in node["parents"])):
                    hooks.update("." + name for name in node["attrs"].get("class", "").split())
                    if "id" in node["attrs"]:
                        hooks.add("#" + node["attrs"]["id"])
        for selectors, body, context in rules((ROOT / "assets/site.css").read_text()):
            for selector in selectors.split(","):
                selector_hooks = set(re.findall(r"[.#][\w-]+", selector))
                # Conservatively include shared hooks and broad element/universal rules.
                if not selector_hooks or hooks & selector_hooks:
                    for value in re.findall(r"(?:^|;)\s*order\s*:\s*([^;]+)", body):
                        with self.subTest(selector=selector, context=context):
                            self.assertRegex(value.strip(), r"^[+-]?0+(?:\s*!important)?$")

    def test_possible_path_desktop_grid_and_phone_order(self):
        parsed_rules = list(rules((ROOT / "assets/site.css").read_text()))
        base = {selector: body for selector, body, context in parsed_rules if not context}
        desktop = {selector: body for selector, body, context in parsed_rules
                   if context == ("@media screen and (min-width: 960px)",)}
        phone = {selector: body for selector, body, context in parsed_rules
                 if context == ("@media screen and (max-width: 959px)",)}
        self.assertIn("display: grid", base[".calculator-workspace"])
        self.assertIn("grid-template-columns: minmax(0, 1.65fr) minmax(280px, 1fr)", desktop[".calculator-workspace"])
        for child, column in (("department-controls", 1), ("dash-out", 2)):
            body = desktop[f".calc.dash.sample-calc .calculator-workspace > .{child}"]
            self.assertRegex(body, rf"(?:^|;)\s*grid-column:\s*{column}\s*;")
            self.assertRegex(body, r"(?:^|;)\s*grid-row:\s*1\s*;")
        for declaration in ("position: sticky", "max-height: calc(100dvh - var(--bar-h) - 32px)", "overflow-y: auto"):
            self.assertIn(declaration, desktop[".calc.dash.sample-calc .calculator-workspace > .dash-out"])
        self.assertIn("grid-column: 1 / -1", base[".possible-path"])
        self.assertIn("grid-column: 1 / -1", base[".calculator-notes"])
        self.assertIn("max-width: 66ch", base[".calculator-notes > .fold-body"])
        self.assertIn("padding-bottom: calc(96px", phone[".calc.dash.sample-calc.summary-showing"])
        self.assertNotIn(".calc.dash.sample-calc", phone)
        self.assertIn("min-height: 44px", phone[".calc-summary a"])
        self.assertIn("min-height: 44px", base[".path-horizon span"])
        self.assertIn("font-size: 14px", base[".path-horizon span"])
        self.assertIn("height: 300px", base[".path-plot"])
        plot_heights = [body for selector, body, _ in parsed_rules if selector.endswith(".path-plot") and "height:" in body]
        self.assertEqual(len(plot_heights), 1)
        for pseudo in ("::-webkit-meter-bar", "::-webkit-meter-optimum-value", "::-webkit-meter-suboptimum-value",
                       "::-webkit-meter-even-less-good-value", "::-moz-meter-bar"):
            self.assertTrue(any(".technical meter" + pseudo in selector and "background:" in body
                                for selector, body, _ in parsed_rules), pseudo)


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
                    meters = [a for _, a in parsed.nodes if a.get("role") == "meter"]
                    self.assertEqual(len(meters), 1)
                    self.assertEqual(meters[0]["aria-valuemin"], "0")
                    self.assertGreater(float(meters[0]["aria-valuemax"]), float(meters[0]["aria-valuenow"]))
                    self.assertIn(sales, source)
                    self.assertEqual(len(re.findall(r'id="share-bar-\d" style="width:[\d.]+%"', source)), 7)
                    self.assertEqual(source.count(f'id="{anchor}"'), 1)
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
