/* Offline canvas execution. This does not claim browser layout measurements. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const geometry = JSON.parse(process.argv[2]);
for (const file of ['src/site.js', 'assets/site.js']) {
  let source = fs.readFileSync(file, 'utf8');
  if (file.startsWith('src/')) source = source.replace('var matrix = null;', 'var matrix = ' + JSON.stringify(geometry) + ';');
  const start = source.indexOf("(function () {\n  var cv = document.querySelector('canvas.hero-rays')");
  assert(start >= 0);
  const script = source.slice(start, source.indexOf('\n})();', start) + 6);
  assert(!script.includes('bezierCurveTo'));
  assert(!script.includes('var pole'));
  for (const width of [390, 768, 1440]) {
    function fixture(reduced) {
      let measuring = true, next = 0, observer, preferenceChanged, mutation, layouts = 0, paused = false;
      let artWidth = width <= 820 ? (width >= 620 ? Math.min(width * .64, 520) : Math.min(width * .84, 360)) : Math.min(width * .38, 480);
      const frames = new Map(), timers = new Map(), events = {}, windowEvents = {};
      const strokes = [], holes = [], gradients = [], dots = [], clips = [];
      const ctx = {
        globalAlpha: 1, dash: [], stack: [], current: [],
        setTransform() {}, clearRect(...args) { holes.push(args); }, fillRect() {}, drawImage() {},
        beginPath() { this.current = []; }, moveTo(...p) { this.current.push(p); }, lineTo(...p) { this.current.push(p); },
        rect(...b) { clips.push(b); }, clip() {},
        arc(x, y, radius) { this.current = [x, y, radius]; },
        fill() { dots.push({ point: this.current, alpha: this.globalAlpha }); },
        createRadialGradient(...args) { gradients.push(args); return { addColorStop() {} }; },
        createLinearGradient() { return { addColorStop() {} }; },
        save() { this.stack.push([this.globalAlpha, this.dash, this.strokeStyle, this.fillStyle]); },
        restore() { [this.globalAlpha, this.dash, this.strokeStyle, this.fillStyle] = this.stack.pop(); },
        setLineDash(dash) { this.dash = dash; },
        stroke(path) {
          if (this.strokeStyle === '#4B5BFF') strokes.push({ path, points: this.current, dash: this.dash,
            offset: this.lineDashOffset, alpha: this.globalAlpha, width: this.lineWidth, style: this.strokeStyle });
        },
      };
      function box(values) {
        const el = { offsetParent: null };
        for (const [key, get] of Object.entries(values)) Object.defineProperty(el, key, { get() {
          assert(measuring, 'layout read during a frame'); layouts++; return get();
        } });
        return el;
      }
      const mark = box({ offsetLeft: () => width * .7 - 70, offsetTop: () => 260, offsetWidth: () => 140, offsetHeight: () => 140 });
      const fragment = box({ offsetLeft: () => width - artWidth, offsetTop: () => width <= 820 ? 580 : 0,
        offsetWidth: () => artWidth, offsetHeight: () => artWidth * 736 / 616 });
      const text = box({ offsetLeft: () => 20, offsetTop: () => 100, offsetWidth: () => 180, offsetHeight: () => 60 });
      const hero = {
        get clientWidth() { assert(measuring); layouts++; return width; },
        get clientHeight() { assert(measuring); layouts++; return width <= 820 ? 1180 : 900; },
        classList: { contains: () => paused },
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
        MutationObserver: class { constructor(fn) { mutation = fn; } observe() {} },
      };
      class Path {
        constructor() { this.points = []; }
        moveTo(...p) { assert(p.every(Number.isFinite)); this.points.push(p); }
        lineTo(...p) { assert(p.every(Number.isFinite)); this.points.push(p); }
        closePath() { this.closed = true; }
      }
      vm.runInNewContext(script, { document: doc, window: win, Path2D: Path });
      measuring = false;
      return { strokes, gradients, holes, dots, clips, frames, canvas, get layouts() { return layouts; },
        frame(now) { strokes.length = 0; dots.length = 0; const pending = [...frames.values()]; frames.clear(); pending.forEach(fn => fn(now)); },
        hidden(on) { doc.hidden = on; events.visibilitychange(); },
        visible(on) { observer([{ isIntersecting: on }]); },
        pause(on) { paused = on; mutation(); },
        reduce(on) { preference.matches = on; preferenceChanged(); },
        resize() {
          measuring = true; artWidth *= .91; windowEvents.resize(); windowEvents.resize(); assert.equal(timers.size, 1);
          for (const fn of timers.values()) fn(); timers.clear(); measuring = false;
        },
      };
    }
    const still = fixture(true);
    assert.equal(still.strokes.length, 0, 'reduced motion must draw no blue paths or pulses');
    assert.equal(still.frames.size, 0);
    assert.equal(still.dots.length, geometry.mechanism_nodes.length + 4);
    assert(still.dots.every(d => d.alpha === .16));
    // Independent projection into the CSS-sized image box. These are fixture coordinates,
    // not a substitute for tools/check_hero_transform.py's browser measurements.
    const artWidth = width <= 820 ? (width >= 620 ? Math.min(width * .64, 520) : Math.min(width * .84, 360)) : Math.min(width * .38, 480);
    const artHeight = artWidth * 736 / 616, imageHeight = artHeight;
    const imageWidth = imageHeight * 1200 / 1434;
    for (let i = 0; i < 4; i++) {
      const [x, y] = geometry.orbit_nodes[i].xy;
      const expected = [width - imageWidth + (x - 464) / 616 * imageWidth,
        (width <= 820 ? 580 : 0) + y / 736 * imageHeight];
      const actual = still.dots[geometry.mechanism_nodes.length + i].point;
      const error = Math.hypot(actual[0] - expected[0], actual[1] - expected[1]);
      assert(error <= 3);
      if (file === 'assets/site.js' && width !== 768) console.log(JSON.stringify({
        fixture: [width, width === 390 ? 844 : 900], name: geometry.orbit_nodes[i].name,
        computed: actual.slice(0, 2), imageBoxProjection: expected, error,
        clipped: expected[0] > width,
      }));
    }
    assert(still.holes.some(b => b.join() === '30,150,270,90' || b.join() === '40,200,360,120'));
    const originalDot = still.dots[0].point;
    still.dots.length = 0; still.resize();
    assert.notDeepEqual(still.dots[0].point, originalDot);
    assert.equal(still.strokes.length, 0);
    assert.equal(still.frames.size, 0);
    const moving = fixture(false), layoutCount = moving.layouts;
    const initial = moving.strokes.filter(s => s.path && s.alpha > 0);
    assert.equal(new Set(initial.map(s => s.path)).size, geometry.arcs.length + geometry.axes.length);
    assert(initial.every(s => s.style === '#4B5BFF' && s.width === 1 && s.dash.length === 2));
    assert.equal(new Set(initial.map(s => s.offset)).size > 4, true);
    assert.equal(moving.clips[0][0] + moving.clips[0][2], width);
    const originalPath = initial[0].path;
    for (let frame = 1; frame <= 360; frame++) {
      moving.frame(frame * 1000 / 30 + 1);
      for (const stroke of moving.strokes.filter(s => !s.path)) {
        assert(stroke.points.length === 2);
        assert(Math.hypot(stroke.points[1][0] - stroke.points[0][0], stroke.points[1][1] - stroke.points[0][1]) <= 16.001);
        assert(stroke.alpha <= .2 && stroke.width === 1);
      }
    }
    assert.equal(moving.layouts, layoutCount);
    assert(moving.strokes.some(s => s.path && !initial.some(before => before.offset === s.offset)));
    assert.equal(moving.strokes.find(s => s.path).path, originalPath, 'geometry stays cached across frames');
    moving.hidden(true); assert.equal(moving.frames.size, 0);
    moving.hidden(false); assert.equal(moving.frames.size, 1);
    moving.visible(false); assert.equal(moving.frames.size, 0);
    moving.visible(true); assert.equal(moving.frames.size, 1);
    moving.pause(true); assert.equal(moving.frames.size, 0);
    moving.pause(false); assert.equal(moving.frames.size, 1);
    moving.strokes.length = 0; moving.reduce(true);
    assert.equal(moving.frames.size, 0);
    assert.equal(moving.strokes.length, 0);
    moving.reduce(false); assert.equal(moving.frames.size, 1);
    moving.strokes.length = 0; moving.resize();
    assert.notEqual(moving.strokes.find(s => s.path).path, originalPath);
  }
}
console.log('PASS source and built matrix: phone, tablet, wide; source polylines, still nodes, pulses, short links, pause, resize, cached layout');
