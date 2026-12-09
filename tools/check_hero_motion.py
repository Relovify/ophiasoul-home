#!/usr/bin/env python3
"""Offline checks for the moving hero, image delivery and isolated CTA rim."""
from pathlib import Path
import hashlib
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "src/site.css").read_text()
JS = (ROOT / "src/site.js").read_text()


class HeroMotionChecks(unittest.TestCase):
    def test_ratified_mark_and_home_image_geometry(self):
        self.assertEqual(hashlib.sha256((ROOT / "assets/img-1e10bae4b7.png").read_bytes()).hexdigest(),
                         "1e10bae4b76bf64c620b2e76e40cac2999f6767b3a33b4a06189d5f748b39f4f")
        for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
            for language in ("", "en/"):
                file = ROOT / prefix / language / "index.html"
                page = file.read_text()
                image = re.search(r'<div class="cover-mark"><picture><source[^>]+>(<img[^>]+>)</picture>', page)[1]
                self.assertNotIn("srcset", image)
                self.assertIn('width="480" height="480"', image)
                self.assertIn('fetchpriority="high"', image)
                stylesheet = re.search(r'<link rel="stylesheet" href="([^"]+)"', page)[1]
                self.assertEqual((file.parent / stylesheet).resolve(), ROOT / "assets/site.css")
                source = re.search(r' src="([^"]+)"', image)[1]
                self.assertEqual((file.parent / source).resolve(), ROOT / "assets/img-1e10bae4b7.png")
                self.assertNotRegex(page, r"bezel")

    def test_mark_pictures_keep_png_fallbacks_and_prioritize_only_the_hero(self):
        for file in ROOT.rglob("*.html"):
            page = file.read_text()
            marks = re.findall(r'<div class="cover-mark"><picture>(<source[^>]+>)(<img[^>]+>)</picture>', page)
            self.assertEqual(len(marks), page.count('<div class="cover-mark">'), str(file))
            for index, (source, image) in enumerate(marks):
                webp = dict(re.findall(r'([\w-]+)="([^"]*)"', source))
                png = dict(re.findall(r'([\w-]+)="([^"]*)"', image))
                self.assertEqual(webp["type"], "image/webp")
                self.assertEqual(webp["srcset"], png.get("srcset", png["src"]).replace(".png", ".webp"))
                self.assertEqual(webp.get("sizes"), png.get("sizes"))
                for candidate in webp["srcset"].split(","):
                    self.assertTrue((file.parent / candidate.strip().split()[0]).is_file())
                self.assertEqual((png["width"], png["height"]), ("480", "480"))
                language = re.search(r'<html\b[^>]*lang="([^"]+)"', page)[1]
                expected_alt = ("[line to approve]" if language == "en" else "Símbolo de Ophiasoul") if file.name == "index.html" and index == 0 else ""
                self.assertEqual(png["alt"], expected_alt)
                if index == 0:
                    self.assertEqual(png.get("fetchpriority"), "high")
                    self.assertNotIn("loading", png)
                else:
                    self.assertNotIn("fetchpriority", png)
                    self.assertEqual(png.get("loading"), "lazy")
                    self.assertEqual(png.get("decoding"), "async")
        self.assertIn(".cover-mark > picture { display: contents; }", CSS)

    def test_rays_restore_depth_and_packets_with_idle_start_and_pausing(self):
        rays = JS.split("  /* The comp's three ray", 1)[1].split("  /* 3.", 1)[0]
        for required in ("window.requestIdleCallback(init", "window.addEventListener('load', later",
                         "small ? 1.5 : 2", "small ? 44 : 72", "L < 3", "[.06, .085, .11]",
                         "t * .006 * (.6 + it.z)", "Math.sin(t * .07)", "t * .045",
                         "1000 / 30", "document.hidden", "vis ? play() : stop()",
                         "window.cancelAnimationFrame(raf)", "draw(still ? 41 : 0)",
                         "if (still || raf || !vis || document.hidden) return",
                         "window.clearTimeout(resizeTimer)", "}, 150)",
                         "querySelectorAll('[data-clear]')", "shadowBlur = 48", "destination-in",
                         "createRadialGradient", "createLinearGradient"):
            self.assertIn(required, rays)
        for prefix in ("", "en/"):
            page = (ROOT / prefix / "index.html").read_text()
            self.assertIn('<canvas class="hero-rays" aria-hidden="true"></canvas>', page)
            self.assertEqual(len(re.findall(r'<(?:p|h1|a) data-clear|<a class="cta hero-cta" data-clear', page)), 4)

    def test_hero_art_restored_rim_is_four_seconds_and_reduced_motion_is_still(self):
        for restored in ("hero-glyph-float", "hero-metal-pulse", "hero-metal-sweep", "mark-sheen"):
            self.assertIn(restored, CSS)
        self.assertNotIn("hero-content-enter", CSS)
        self.assertIn(".hero-cta::before, .hero-cta .cta-glow::before { animation: hero-rim 4s linear infinite; }", CSS)
        self.assertIn(".hero-cta::before, .hero-cta .cta-glow::before { animation: none; transition: none; }", CSS)
        self.assertIn(".rim-paused .hero-cta::before, .rim-paused .hero-cta .cta-glow::before { animation-play-state: paused; }", CSS)
        self.assertRegex(CSS, r"@media \(prefers-reduced-motion: reduce\) \{[^@]*?\.hero-cta \.cta-glow \{ display: none; \}")
        self.assertIn("--rim-highlight: #FFF6DC", CSS)
        self.assertIn("--rim-tint: #D8C58D", CSS)
        self.assertIn("transparent 0deg 260deg", CSS)
        glow = re.search(r"\.hero-cta \.cta-glow \{([^}]+)\}", CSS)[1]
        for declaration in ("position: absolute", "inset: -10px", "border-radius: inherit",
                            "pointer-events: none", "filter: blur(3px)"):
            self.assertIn(declaration, glow)
        ring = re.search(r"\.hero-cta::before, \.hero-cta \.cta-glow::before \{([^}]+mask-composite: exclude;[^}]*)\}", CSS)[1]
        self.assertIn("border-radius: inherit", ring)
        self.assertNotIn("filter:", ring)
        self.assertNotRegex(glow + ring, r"#[0-9a-fA-F]+|rgba?\(|hsla?\(")
        self.assertIn(".hero-cta .cta-glow::before { inset: 0; padding: 8px; }", CSS)
        self.assertNotIn("clip-path", glow + ring)
        self.assertNotIn("clip-path: polygon(evenodd", CSS)
        self.assertNotIn(".hero-cta::after", CSS)
        self.assertIn("mask-composite: exclude", CSS)
        self.assertIn("padding: 2px", CSS)
        self.assertIn(".hero-cta .cta-season { z-index: 1; }", CSS)
        self.assertNotIn("overflow", re.search(r"\.cta \{([^}]+)\}", CSS)[1])
        for page in ROOT.rglob("*.html"):
            source = page.read_text()
            self.assertEqual(source.count('class="cta hero-cta"'), 1 if page.name == "index.html" else 0)
            self.assertEqual(source.count('class="cta-glow"'), 1 if page.name == "index.html" else 0)
            if page.name == "index.html":
                hero = re.search(r'<a\b[^>]*class="cta hero-cta"[^>]*>(.*?)</a>', source, re.S)[1]
                self.assertIn('<span class="cta-glow" aria-hidden="true"></span>', hero)
        self.assertRegex((ROOT / "_config.yml").read_text(), r"(?m)^  - tools$")

    def test_field_lines_draw_still_without_packets_and_share_the_ray_lifecycle(self):
        result = subprocess.run(["node", "-e", r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
for (const file of ['src/site.js', 'assets/site.js']) {
  const source = fs.readFileSync(file, 'utf8');
  const start = source.indexOf("(function () {\n  var cv = document.querySelector('canvas.hero-rays')");
  assert(start >= 0);
  const script = source.slice(start, source.indexOf('\n})();', start) + 6);
  for (const width of [390, 768, 1440]) {
    function fixture(reduced) {
      let measuring = true, next = 0, observer, preferenceChanged, layouts = 0;
      const frames = new Map(), timers = new Map(), events = {}, windowEvents = {};
      const strokes = [], holes = [], gradients = [];
      const ctx = {
        globalAlpha: 1, dash: [], shift: [0, 0], stack: [],
        setTransform() {}, clearRect(...args) { holes.push(args); }, fillRect() {},
        beginPath() {}, moveTo() {}, lineTo() {}, drawImage() {},
        createRadialGradient() { return { addColorStop() {} }; },
        createLinearGradient() {
          const stops = []; gradients.push(stops);
          return { addColorStop(...stop) { stops.push(stop); } };
        },
        save() { this.stack.push([this.globalAlpha, this.dash, this.shift]); },
        restore() { [this.globalAlpha, this.dash, this.shift] = this.stack.pop(); },
        translate(x, y) { this.shift = [x, y]; },
        setLineDash(dash) { this.dash = dash; },
        stroke(path) {
          if (path) strokes.push({ path, dash: this.dash, offset: this.lineDashOffset,
            alpha: this.globalAlpha, shift: this.shift, width: this.lineWidth, style: this.strokeStyle });
        },
      };
      function box(x, y, w, h) {
        const el = { offsetParent: null };
        for (const [key, value] of Object.entries({ offsetLeft: x, offsetTop: y, offsetWidth: w, offsetHeight: h })) {
          Object.defineProperty(el, key, { get() {
            assert(measuring, 'layout read during a frame'); layouts++; return value;
          } });
        }
        return el;
      }
      const mark = box(width * .7 - 70, 260, 140, 140);
      const fragment = box(width * .65, 100, width * .3, 350);
      const text = box(20, 100, 180, 60);
      const hero = {
        get clientWidth() { assert(measuring); layouts++; return width; },
        get clientHeight() { assert(measuring); layouts++; return 844; },
        querySelector(selector) { return selector === '.art-r71' ? fragment : mark; },
        querySelectorAll() { return [text]; },
      };
      const canvas = { parentNode: hero, getContext: () => ctx, classList: { add() {} }, setAttribute() {} };
      const preference = { matches: reduced, addEventListener(event, fn) { preferenceChanged = fn; } };
      const doc = {
        hidden: false, readyState: 'complete', querySelector: () => canvas,
        createElement: () => ({ getContext: () => ctx }),
        addEventListener(event, fn) { events[event] = fn; },
      };
      const win = {
        devicePixelRatio: 2, matchMedia: () => preference, performance: { now: () => 0 },
        requestIdleCallback(fn) { fn(); },
        requestAnimationFrame(fn) { frames.set(++next, fn); return next; },
        cancelAnimationFrame(id) { frames.delete(id); },
        setTimeout(fn) { timers.set(++next, fn); return next; }, clearTimeout(id) { timers.delete(id); },
        addEventListener(event, fn) { windowEvents[event] = fn; },
        IntersectionObserver: class { constructor(fn) { observer = fn; } observe() {} },
      };
      class Path {
        constructor() { this.curves = []; }
        moveTo(...point) { this.start = point; }
        bezierCurveTo(...curve) { assert(curve.every(Number.isFinite)); this.curves.push(curve); }
      }
      vm.runInNewContext(script, { document: doc, window: win, Path2D: Path });
      measuring = false;
      return { strokes, gradients, holes, frames, canvas, get layouts() { return layouts; },
        frame(now) { strokes.length = 0; const pending = [...frames.values()]; frames.clear(); pending.forEach(fn => fn(now)); },
        hidden(on) { doc.hidden = on; events.visibilitychange(); },
        visible(on) { observer([{ isIntersecting: on }]); },
        reduce(on) { preference.matches = on; preferenceChanged(); },
        resize() {
          measuring = true; windowEvents.resize(); windowEvents.resize(); assert.equal(timers.size, 1);
          for (const fn of timers.values()) fn(); timers.clear(); measuring = false;
        },
      };
    }
    const count = width < 640 ? 6 : 8;
    const still = fixture(true);
    assert.equal(still.strokes.length, count);
    assert.equal(still.frames.size, 0);
    assert(still.strokes.every(s => s.dash.length === 0 && s.shift.every(v => v === 0)));
    assert(still.strokes.every(s => s.path.curves.length === 2 && s.width === (width < 640 ? 1 : 1.25)));
    assert(still.gradients.some(stops => stops.length === 3 && stops[0][1] === 'rgba(75,91,255,.5)'));
    assert(still.holes.some(b => b.join() === '30,150,270,90' || b.join() === '40,200,360,120'));
    const originalPath = still.strokes[0].path;
    still.strokes.length = 0; still.resize();
    assert.equal(still.strokes.length, count);
    assert.notEqual(still.strokes[0].path, originalPath);
    assert(still.strokes.every(s => s.dash.length === 0));
    assert.equal(still.frames.size, 0);
    const moving = fixture(false), layoutCount = moving.layouts;
    const initial = moving.strokes.filter(s => s.dash.length && s.alpha > 0);
    assert(initial.length > 0 && initial.length < count);
    assert(initial.every(s => s.style === '#4B5BFF'));
    assert.equal(new Set(initial.map(s => s.offset)).size, initial.length);
    const initialShift = moving.strokes[0].shift;
    for (let frame = 1; frame <= 90; frame++) moving.frame(frame * 1000 / 30 + 1);
    assert.equal(moving.layouts, layoutCount);
    assert.notDeepEqual(moving.strokes[0].shift, initialShift);
    assert(moving.strokes.some(s => s.dash.length && !initial.some(before => before.offset === s.offset)));
    moving.hidden(true); assert.equal(moving.frames.size, 0);
    moving.hidden(false); assert.equal(moving.frames.size, 1);
    moving.visible(false); assert.equal(moving.frames.size, 0);
    moving.visible(true); assert.equal(moving.frames.size, 1);
    moving.strokes.length = 0; moving.reduce(true);
    assert.equal(moving.frames.size, 0);
    assert.equal(moving.strokes.length, count);
    assert(moving.strokes.every(s => s.dash.length === 0 && s.shift.every(v => v === 0)));
    moving.reduce(false); assert.equal(moving.frames.size, 1);
  }
}
console.log('PASS field lines: source and built script; phone, tablet, wide; still, packets, pause, resize, cached layout');
"""], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
