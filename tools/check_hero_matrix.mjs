/* Offline canvas execution. Browser alignment is checked separately. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const geometry = JSON.parse(process.argv[2] ?? fs.readFileSync('assets/site.js', 'utf8').match(/var matrix = (\{[^\n]+\});/)[1]);
for (const file of ['src/site.js', 'assets/site.js']) {
  let source = fs.readFileSync(file, 'utf8');
  if (file.startsWith('src/')) source = source.replace('var matrix = null;', 'var matrix = ' + JSON.stringify(geometry) + ';');
  const start = source.indexOf("(function () {\n  var cv = document.querySelector('canvas.hero-rays')");
  assert(start >= 0);
  const script = source.slice(start, source.indexOf('\n})();', start) + 6);
  assert(!script.includes('bezierCurveTo'));
  assert(!script.includes('var pole'));
  for (const width of [390, 768, 1440]) {
    function fixture(reduced, loaded = true, hasSheen = true, request = false) {
      let measuring = true, next = 0, observer, preferenceChanged, mutation, layouts = 0, paused = false, image, resized;
      let artWidth = width <= 820 ? (width >= 620 ? Math.min(width * .64, 520) : Math.min(width * .84, 360)) : Math.min(width * .38, 480);
      const frames = new Map(), timers = new Map(), events = {}, windowEvents = {};
      const draws = [], holes = [], gradients = [], dots = [], blueStrokes = [];
      function makeCanvas() {
        const canvas = { classList: { add() {} }, setAttribute() {} };
        const ctx = {
          globalAlpha: 1, globalCompositeOperation: 'source-over',
          setTransform() {}, clearRect(...args) { holes.push(args); },
          fillRect(...box) { draws.push({ canvas, fill: box, style: this.fillStyle }); },
          drawImage(image, ...box) { draws.push({ canvas, image, box, op: this.globalCompositeOperation, alpha: this.globalAlpha }); },
          beginPath() {}, moveTo() {}, lineTo() {},
          arc(x, y, radius) { this.point = [x, y, radius]; },
          fill() { dots.push({ canvas, point: this.point, alpha: this.globalAlpha }); },
          createRadialGradient(...args) { const g = { args, stops: [], addColorStop(...s) { this.stops.push(s); } }; gradients.push({ canvas, g }); return g; },
          createLinearGradient(...args) { return { args, stops: [], addColorStop(...s) { this.stops.push(s); } }; },
          stroke() { if (this.strokeStyle === '#4B5BFF') blueStrokes.push(canvas); },
        };
        canvas.getContext = () => ctx; return canvas;
      }
      function box(values) {
        const el = { offsetParent: null };
        for (const [key, get] of Object.entries(values)) Object.defineProperty(el, key, { get() {
          assert(measuring, 'layout read during a frame'); layouts++; return get();
        } });
        return el;
      }
      const mark = box({ offsetLeft: () => width * .7 - 70, offsetTop: () => 260, offsetWidth: () => 140, offsetHeight: () => 140 });
      const sheen = box({ offsetLeft: () => width * .7 - 70, offsetTop: () => 160, offsetWidth: () => 140, offsetHeight: () => 140 });
      const fragment = box({ offsetLeft: () => width - artWidth, offsetTop: () => width <= 820 ? 580 : 0,
        offsetWidth: () => artWidth, offsetHeight: () => artWidth * 736 / 616 });
      const text = box({ offsetLeft: () => 20, offsetTop: () => 100, offsetWidth: () => 180, offsetHeight: () => 60 });
      const hero = {
        get clientWidth() { assert(measuring); layouts++; return width; },
        get clientHeight() { assert(measuring); layouts++; return width <= 820 ? 1180 : 900; },
        classList: { contains: name => name === 'intake-art' ? request : paused },
        querySelector(selector) {
          if (selector === '.art-r71') return fragment;
          if (selector === '.art-gears') return request ? fragment : null;
          if (selector === '.cover-mark .mark-sheen') return hasSheen && !request ? sheen : null;
          assert.equal(selector, '.cover-mark img.mark');
          return request ? null : mark;
        },
        querySelectorAll() { return [text]; },
      };
      const canvas = makeCanvas(); canvas.parentNode = hero;
      const preference = { matches: reduced, addEventListener(event, fn) { preferenceChanged = fn; } };
      const doc = {
        currentScript: { src: 'file:///offline/assets/site.js' },
        hidden: false, readyState: 'complete', querySelector: () => canvas, createElement: makeCanvas,
        addEventListener(event, fn) { events[event] = fn; },
      };
      const win = {
        Path2D: class { moveTo() {} lineTo() {} arc() {} closePath() {} rect() {} },
        Image: class { constructor() { image = this; this.src = ''; this.onload = null; this.complete = loaded; this.naturalWidth = loaded ? 616 : 0; this.naturalHeight = loaded ? 736 : 0; } },
        devicePixelRatio: 2, matchMedia: () => preference, performance: { now: () => 0 },
        requestIdleCallback(fn) { fn(); },
        requestAnimationFrame(fn) { frames.set(++next, fn); return next; }, cancelAnimationFrame(id) { frames.delete(id); },
        setTimeout(fn) { timers.set(++next, fn); return next; }, clearTimeout(id) { timers.delete(id); },
        addEventListener(event, fn) { windowEvents[event] = fn; },
        IntersectionObserver: class { constructor(fn) { observer = fn; } observe() {} },
        MutationObserver: class { constructor(fn) { mutation = fn; } observe() {} },
        ResizeObserver: class { constructor(fn) { resized = fn; } observe(target) { assert.equal(target, hero); } },
      };
      vm.runInNewContext(script, { document: doc, window: win, URL });
      measuring = false;
      return { draws, gradients, holes, dots, blueStrokes, frames, canvas, image, get layouts() { return layouts; },
        frame(now) { draws.length = 0; dots.length = 0; gradients.length = 0; const pending = [...frames.values()]; frames.clear(); pending.forEach(fn => fn(now)); },
        hidden(on) { doc.hidden = on; events.visibilitychange(); }, visible(on) { observer([{ isIntersecting: on }]); },
        pause(on) { paused = on; mutation(); }, reduce(on) { preference.matches = on; preferenceChanged(); },
        load() { image.complete = true; image.naturalWidth = 616; image.naturalHeight = 736; image.onload(); },
        resize() {
          measuring = true; artWidth *= .91; windowEvents.resize(); windowEvents.resize(); assert.equal(timers.size, 1);
          for (const fn of timers.values()) fn(); timers.clear(); measuring = false;
        },
        resizeStep() {
          assert(resized, 'request art observes changing step geometry');
          measuring = true; artWidth *= .91; resized();
          assert.equal(timers.size, 1);
          for (const fn of timers.values()) fn(); timers.clear(); measuring = false;
        },
      };
    }
    const still = fixture(true);
    for (const reduced of [false, true]) {
      const form = fixture(reduced, true, false, true);
      assert(form.draws.some(draw => draw.image === form.image), 'request art renders without a cover mark');
      assert.equal(form.frames.size, reduced ? 0 : 1);
      form.resizeStep();
      form.hidden(true); assert.equal(form.frames.size, 0);
      form.hidden(false); assert.equal(form.frames.size, reduced ? 0 : 1);
      form.visible(false); assert.equal(form.frames.size, 0);
      form.visible(true); assert.equal(form.frames.size, reduced ? 0 : 1);
      if (reduced) assert.equal(form.dots.length, 0);
    }
    // James: "Keep the one that fades away as a preview."
    // Distinct image and sheen boxes catch accidental use of the hidden image's centre.
    const pixelRatio = width < 640 ? 1.5 : 2;
    for (const [scene, y] of [[still, 230], [fixture(false), 230], [fixture(true, true, false), 330]]) {
      const mask = scene.gradients.find(g => g.g.stops[0]?.[1] === 'rgba(0,0,0,1)');
      assert(mask, 'canvas text mask exists');
      assert.equal(mask.g.args[0], width * .7 * pixelRatio);
      assert.equal(mask.g.args[1], y * pixelRatio, 'mask and field centre follows the visible symbol');
    }
    assert.equal(still.frames.size, 0); assert.equal(still.dots.length, 0, 'reduced motion draws no blue light');
    assert.equal(still.blueStrokes.length, 0);
    assert(still.holes.some(b => b.join() === '30,150,270,90' || b.join() === '40,200,360,120'));
    const originalBox = still.draws.find(d => d.image === still.image).box;
    still.draws.length = 0; still.resize();
    assert.notDeepEqual(still.draws.find(d => d.image === still.image).box, originalBox);
    assert.equal(still.dots.length, 0); assert.equal(still.frames.size, 0);
    const moving = fixture(false), layoutCount = moving.layouts;
    assert.equal(moving.image.src, 'file:///offline/assets/hero-r71-wire.png');
    const wire = moving.draws.find(d => d.image === moving.image), maskCanvas = wire.canvas;
    const lights = moving.draws.find(d => d.image === maskCanvas).canvas;
    const composite = moving.draws.find(d => d.image === lights && d.canvas === moving.canvas);
    assert(composite);
    const [left, top, w, h] = composite.box;
    assert.equal(left + w, width); assert.equal(top, width <= 820 ? 580 : 0);
    assert.equal(lights.width, Math.round(w * (width < 640 ? 1.5 : 2)));
    assert.equal(lights.height, Math.round(h * (width < 640 ? 1.5 : 2)));
    assert.equal(maskCanvas.width, lights.width); assert.equal(maskCanvas.height, lights.height);
    const scale = Math.min(w / 1200, h / 1434);
    const expectedBox = [w - scale * 1200, 0, scale * 1200, scale * 1434];
    assert(wire.box.every((value, i) => Math.abs(value - expectedBox[i]) < 1e-9));
    const landmarks = [
      ['cross hub centre', geometry.mechanism_nodes.find(n => n.names.includes('r38 r16 cross hub disc')).xy],
      ['spoked gear hub', geometry.mechanism_nodes.find(n => n.names.includes('r38 r17 lower right wheel raised boss (spoked gear hub)')).xy],
      ['lower orbit dot', geometry.orbit_nodes.find(n => n.name === 'Orbit dot 2').xy],
    ];
    const dpr = width < 640 ? 1.5 : 2;
    for (const [name, p] of landmarks) {
      const uv = [(p[0] - 464) / 616, p[1] / 736];
      const computed = [left + (wire.box[0] + uv[0] * wire.box[2]) * dpr * w / lights.width,
        top + (wire.box[1] + uv[1] * wire.box[3]) * dpr * h / lights.height];
      const expected = [width - scale * 1200 + uv[0] * scale * 1200, top + uv[1] * scale * 1434];
      const error = Math.hypot(computed[0] - expected[0], computed[1] - expected[1]);
      assert(error <= 3);
      if (file === 'assets/site.js' && width !== 768) console.log(JSON.stringify({
        fixture: [width, width === 390 ? 844 : 900], name, computed, expected, error,
      }));
    }
    assert(moving.dots.length >= geometry.arcs.length + geometry.axes.length);
    assert(moving.dots.every(d => d.canvas === lights && d.point[2] >= 20 && d.point[2] <= 40));
    assert(moving.gradients.filter(d => d.canvas === lights).every(d => d.g.stops[0][1] === '#4B5BFF'));
    const firstGlow = moving.dots[0].point;
    const maskPass = moving.draws.findIndex(d => d.canvas === lights && d.image === maskCanvas);
    assert.equal(moving.draws[maskPass].op, 'destination-in'); assert.equal(moving.draws[maskPass].alpha, 1);
    assert(moving.draws.indexOf(composite) > maskPass, 'wire mask precedes hero composite');
    assert(moving.draws.some(d => d.canvas === moving.canvas && d.op === 'destination-in'), 'retain text mask');
    const sweep = moving.draws.find(d => d.canvas === lights && d.fill && d.style?.stops?.length === 3).style;
    assert.equal(sweep.stops[1][1], '#4B5BFF');
    const sweepStart = sweep.args[0];
    for (let frame = 1; frame <= 360; frame++) {
      moving.frame(frame * 40 + 1);
      assert.equal(moving.blueStrokes.length, 0, 'no direct ring trace or straight link');
      assert.equal(moving.frames.size, 1, 'one animation loop');
      assert(moving.draws.some(d => d.canvas === lights && d.image === maskCanvas && d.op === 'destination-in'));
    }
    assert.equal(moving.layouts, layoutCount); assert.notDeepEqual(moving.dots[0].point, firstGlow);
    assert.notEqual(moving.draws.find(d => d.canvas === lights && d.fill && d.style?.stops?.length === 3).style.args[0], sweepStart);
    assert(!moving.draws.some(d => d.image === moving.image), 'cache wire between frames');
    moving.hidden(true); assert.equal(moving.frames.size, 0);
    moving.hidden(false); assert.equal(moving.frames.size, 1);
    moving.visible(false); assert.equal(moving.frames.size, 0);
    moving.visible(true); assert.equal(moving.frames.size, 1);
    moving.pause(true); assert.equal(moving.frames.size, 0);
    moving.pause(false); assert.equal(moving.frames.size, 1);
    moving.dots.length = 0; moving.draws.length = 0; moving.reduce(true);
    assert.equal(moving.frames.size, 0); assert.equal(moving.dots.length, 0);
    assert(!moving.draws.some(d => d.image === lights), 'reduced motion composites no blue light');
    moving.reduce(false); assert.equal(moving.frames.size, 1);
    moving.draws.length = 0; moving.resize();
    assert.notEqual(moving.draws.find(d => d.image === moving.image).canvas, maskCanvas);
    const delayed = fixture(false, false); assert.equal(delayed.dots.length, 0);
    delayed.load(); assert(delayed.dots.length > 0); assert.equal(delayed.frames.size, 1);
    const delayedStill = fixture(true, false); delayedStill.load();
    assert.equal(delayedStill.dots.length, 0); assert.equal(delayedStill.frames.size, 0);
  }
}
console.log('PASS source and built wire motion: phone, tablet, wide; masked round glows, sweep, no traces, reduced motion, delayed load, pause, resize, cached layout');
