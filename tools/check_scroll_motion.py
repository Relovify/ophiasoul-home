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
    def test_band_ground_wins_screen_cascade_on_every_generated_theme(self):
        # Resolve the simple section background selectors in this sheet, including specificity.
        # This is an offline cascade check, not a browser rendering measurement.
        for prefix, ground in (('', 'mix'), ('preview/light/', 'light'),
                               ('preview/dark/', 'dark'), ('preview/mix/', 'mix')):
            for lang in ('', 'en/'):
                page = Page((ROOT / prefix / lang / 'index.html').read_text())
                root = next(n for n in page.nodes if n['tag'] == 'html')
                self.assertEqual(root['attrs']['data-ground'], ground)
                band = page.with_class('scroll-band')[0]
                classes = set(band['attrs']['class'].split())
                siblings = [n for n in page.nodes if n['tag'] == band['tag'] and
                            n['parents'] and n['parents'][-1] is band['parents'][-1]]
                candidates = []
                for order, (selectors, body, context) in enumerate(rules(CSS)):
                    if any(c.startswith('@media') and c != '@media screen' for c in context):
                        continue
                    declarations = re.findall(r'(?:^|;)\s*background(?:-color)?:\s*([^;]+)', body)
                    if not declarations:
                        continue
                    for selector in selectors.split(','):
                        selector = selector.strip()
                        compound = selector.split()[-1]
                        if not re.fullmatch(r'(?:\.[\w-]+)+(?::nth-of-type\(even\))?', compound):
                            continue
                        if not set(re.findall(r'\.([\w-]+)', compound)) <= classes:
                            continue
                        if ':nth-of-type(even)' in compound and (siblings.index(band) + 1) % 2:
                            continue
                        theme = re.search(r'\[data-ground="([^"]+)"\]', selector)
                        if theme and theme[1] != ground:
                            continue
                        layout = re.search(r'\[data-layout="([^"]+)"\]', selector)
                        if layout and not any(n['attrs'].get('data-layout') == layout[1] for n in band['parents']):
                            continue
                        specificity = len(re.findall(r'\.[\w-]+|\[[^]]+\]|:(?!:)[\w-]+', selector))
                        candidates.append((specificity, order, declarations[-1]))
                self.assertEqual(max(candidates)[2], '#FBF9F5', prefix + lang)
                print(f'{prefix}{lang}index.html: screen band ground #FBF9F5 at overlay opacity 0.')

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
                # Both gaps between the three radius-9 nodes lie inside the opaque gradient extent.
                for start, end in ((109, 291), (309, 491)):
                    self.assertTrue(float(attrs['x1']) <= start < end <= float(attrs['x2']))

    def test_home_markup_keeps_words_and_has_one_band_and_six_real_tabs(self):
        for prefix in ('', 'preview/light/', 'preview/dark/', 'preview/mix/'):
            for lang in ('', 'en/'):
                source = (ROOT / prefix / lang / 'index.html').read_text()
                page = Page(source)
                content = build.parse_page(ROOT / 'content' / lang / 'home.md')
                original = (ROOT / 'content' / lang / 'home.md').read_text().casefold()
                self.assertNotIn('js-motion', source)
                self.assertNotIn('statement-pending', source)
                self.assertEqual(len(page.with_class('scroll-band')), 1)
                self.assertEqual(page.with_class('scroll-band')[0]['attrs']['id'], 'agenda')
                product = Page((ROOT / prefix / lang / 'caio.html').read_text())
                product_original = (ROOT / 'content' / lang / 'caio.md').read_text().casefold()
                self.assertEqual(len(page.with_class('flow-node')), 0)
                self.assertEqual(len(product.with_class('flow-node')), 3)
                self.assertEqual(len(product.with_class('flow-pulse')), 1)
                labels = product.with_class('flow-labels')[0]
                for node in product.nodes:
                    if node['tag'] == 'li' and labels in node['parents']:
                        self.assertNotIn('\u00ad', node['text'])
                        self.assertIn(node['text'].casefold(), product_original)
                statement = next(n for n in page.nodes if n['attrs'].get('id') == 'h-personas')
                self.assertEqual(statement['tag'], 'h2')
                self.assertIn('statement', statement['attrs'].get('class', '').split())
                block = next(b for b in content['blocks'] if b['options'].get('id') == 'personas')
                heading = next(it['text'] for it in block['items'] if it['type'] == 'title')
                self.assertEqual(statement['text'], build.plain(heading))
                nav = page.with_class('section-tabs')[0]
                links = [n for n in page.nodes if n['tag'] == 'a' and nav in n['parents']]
                headings = {n['attrs']['id']: n['text'] for n in page.nodes if n['tag'] == 'h2'}
                self.assertEqual(len(links), 6)
                for link in links:
                    block = next(b for b in content['blocks'] if b['options'].get('id') == link['attrs']['href'][1:])
                    self.assertEqual(link['text'], next(it['text'] for it in block['items'] if it['type'] == 'tab'))
                    self.assertNotIn('aria-current', link['attrs'])

    def test_served_pages_have_no_word_reveal_markup(self):
        for path in list(ROOT.glob('*.html')) + list((ROOT / 'en').glob('*.html')) + list((ROOT / 'preview').rglob('*.html')):
            for token in ('statement-word', 'statement-pending', 'scroll-statement'):
                self.assertNotIn(token, path.read_text(), str(path))

    def test_new_and_previous_hidden_motion_states_are_screen_only(self):
        targets = ('header-ready', 'count-final', 'button-shine::after', 'motion-reveal', 'motion-line')
        for selector, body, context in rules(CSS):
            if any(t in selector for t in targets) and re.search(r'opacity:\s*0(?:;|\s)', body):
                self.assertTrue(any(c.startswith('@media screen') for c in context), selector)
        additions = CSS.split('/* Scroll additions:', 1)[1].split('/* Site motion:', 1)[0]
        for selector, body, context in rules(additions):
            if 'animation:' in body:
                self.assertTrue(any(c.startswith('@media screen and (prefers-reduced-motion: no-preference)') for c in context))
        self.assertIn('height: 3rem', next(body for sel, body, _ in rules(CSS) if sel == '.section-tabs'))
        self.assertIn('.section-tabs, .band-ground, .band-edge { display: none; }', CSS)

    def test_new_keyframes_only_change_opacity_and_transform(self):
        for name in ('offer-pulse', 'section-tone'):
            body = re.search(r'@keyframes ' + name + r' \{(.*?)\n\}', CSS, re.S)[1]
            self.assertLessEqual(set(re.findall(r'([\w-]+):', body)), {'opacity', 'transform'})
        self.assertIn('offer-pulse 5.4s linear infinite', CSS)
        self.assertIn('66.666667%, 100%', CSS)
        self.assertIn('animation-timeline: view(block 0px)', CSS)
        self.assertIn('entry 20%, exit 80% { opacity: 1; }', CSS)
        self.assertRegex((ROOT / '_config.yml').read_text(), r'(?m)^  - tools$')

    def test_band_geometry_keeps_all_visible_text_over_opaque_dark(self):
        self.assertIn('padding-top: calc(24vh + 48px)', CSS)
        self.assertIn('padding-bottom: calc(24vh + var(--ml-w)', CSS)
        self.assertIn('height: 20vh', CSS)
        samples = 0
        for viewport in (320, 480, 900, 1440):
            for height in (viewport, viewport * 2, viewport * 5, viewport * 10):
                for top in range(-height, viewport + 1, 2):
                    bottom = top + height
                    alpha = max(0, min(1, (viewport - top) / (viewport * .2), bottom / (viewport * .2)))
                    # Use only the minimum clearance; actual bottom padding is larger.
                    text_top, text_bottom = top + .24 * viewport, bottom - .24 * viewport
                    if text_top < viewport and text_bottom > 0:
                        self.assertEqual(alpha, 1)
                    samples += 1
        print(f'\nBand geometry: {samples} scroll samples; all potentially visible text has opacity 1 behind it.')

    def test_dark_palette_body_and_links_exceed_aa(self):
        body = next(body for selector, body, _ in rules(CSS) if '.slide.scroll-band' in selector and '--ink:' in body)
        ground = re.search(r'\.band-ground \{[^}]*background: (#[0-9A-F]+);', CSS)[1]
        for token in ('ink', 'ink-2', 'head-1', 'head-2', 'accent-text', 'link'):
            ink = re.search(r'--' + token + r': (#[0-9A-F]+);', body)[1]
            ratio = contrast(ink, ground)
            self.assertGreaterEqual(ratio, 4.5, token)
            print(f'{token}: {ink} on {ground} = {ratio:.2f}:1')


if __name__ == '__main__':
    unittest.main(verbosity=2)
