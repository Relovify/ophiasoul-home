// Offline controller checks. This adapter does not measure browser layout.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const script = readFileSync(new URL('../assets/site.js', import.meta.url), 'utf8');
function node(attrs = {}) {
  const classes = new Set();
  return {
    attrs, handlers: {}, hidden: false,
    classList: {
      contains: c => classes.has(c), add: c => classes.add(c), remove: c => classes.delete(c),
      toggle(c, on) { if (on) classes.add(c); else classes.delete(c); },
    },
    style: { values: {}, setProperty(k, v) { this.values[k] = v; } },
    hasAttribute(k) { return k in this.attrs; },
    getAttribute(k) { return this.attrs[k] ?? null; },
    setAttribute(k, v) { this.attrs[k] = v; },
    addEventListener(event, fn) { this.handlers[event] = fn; },
  };
}
function fixture({ width = 1280, observers = true, idle = true, loaded = false, canvas = true } = {}) {
  const root = node({ 'data-home': 'true' }), hero = node(), toggle = node({ 'aria-pressed': 'false' });
  const strip = node(), row = node(), tags = [], copies = [], handlers = {}, observed = [], timers = new Map();
  let rowWidth = 3031.22, fontReady, idleWork, timerId = 0, lines = 0, clears = 0, drawCount = 0;
  row.getBoundingClientRect = () => ({ width: rowWidth });
  strip.querySelector = selector => selector === '.logo-row' ? row : selector === '.logo-toggle' ? toggle : null;
  for (let i = 0; i < 9; i++) {
    tags.push(node({ 'data-tag': String(i), 'aria-pressed': String(i === 0) }));
    copies.push(node({ 'data-tag-copy': String(i) }));
  }
  const gradient = () => ({ addColorStop() {} });
  const context = {
    scale() {}, beginPath() {}, moveTo() {}, lineTo() { lines++; }, stroke() {},
    createRadialGradient: gradient, createLinearGradient: gradient,
    fillRect() { clears++; }, setTransform() {}, drawImage() { drawCount++; },
  };
  const rays = { parentNode: hero, getContext: () => context };
  hero.clientWidth = width; hero.clientHeight = 900;
  hero.getBoundingClientRect = () => ({ top: 64, left: 0 });
  hero.querySelector = () => ({ getBoundingClientRect: () => ({ top: 128, left: width / 2, width: 240, height: 240 }) });
  hero.querySelectorAll = () => Array.from({ length: 4 }, () => ({ getBoundingClientRect: () => ({ top: 200, left: 24, width: 200, height: 60 }) }));
  const doc = {
    documentElement: root, readyState: loaded ? 'complete' : 'loading',
    fonts: { ready: { then(fn) { fontReady = fn; } } },
    querySelector(selector) {
      if (selector === '[data-home] .slide.cover') return hero;
      if (selector === 'canvas.hero-rays' && canvas) return rays;
      return null;
    },
    querySelectorAll(selector) {
      if (selector === '.logo-strip') return [strip];
      if (selector === '[data-tag]') return tags;
      if (selector === '[data-tag-copy]') return copies;
      return [];
    },
    createElement(tag) { assert.equal(tag, 'canvas'); return { getContext: () => context }; },
    addEventListener() {},
  };
  const win = {
    innerHeight: 900, scrollY: 0, devicePixelRatio: 3,
    addEventListener(event, fn) { (handlers[event] ??= []).push(fn); },
    requestAnimationFrame(fn) { assert.equal(fn.name, 'follow', 'only the functional header may schedule a frame'); fn(); },
    setTimeout(fn, delay) { timers.set(++timerId, { fn, delay }); return timerId; },
    clearTimeout(id) { timers.delete(id); },
  };
  if (idle) win.requestIdleCallback = fn => { idleWork = fn; };
  if (observers) win.IntersectionObserver = class {
    constructor(callback) { this.callback = callback; this.targets = new Set(); observed.push(this); }
    observe(target) { this.targets.add(target); }
    emit(target, on) { this.callback([{ target, isIntersecting: on }]); }
  };
  runInNewContext(script, { document: doc, window: win });
  return {
    root, hero, strip, toggle, tags, copies, rays, observed, timers,
    get lines() { return lines; }, get clears() { return clears; }, get drawCount() { return drawCount; },
    fonts() { fontReady(); }, idle() { idleWork(); },
    emit(event) { (handlers[event] ??= []).forEach(fn => fn()); },
    resizeRow(value) { rowWidth = value; this.emit('resize'); },
    flush() { const tasks = [...timers.values()]; timers.clear(); tasks.forEach(task => task.fn()); },
  };
}
let passed = 0;
function check(name, run) { run(); passed++; console.log('PASS ' + name); }
check('carousel measures 32 px/s, toggles pause and preserves user pause offscreen', () => {
  for (const observers of [false, true]) {
    const f = fixture({ observers, canvas: false });
    assert.equal(f.strip.style.values['--logo-duration'], undefined);
    f.fonts(); assert(f.strip.classList.contains('logo-ready'));
    assert.equal(parseFloat(f.strip.style.values['--logo-duration']) * 32, 3031.22);
    for (const width of [2935.22, 3031.22]) {
      f.resizeRow(width); assert.equal(parseFloat(f.strip.style.values['--logo-duration']) * 32, width);
    }
    f.toggle.handlers.click();
    assert.equal(f.toggle.attrs['aria-pressed'], 'true');
    assert(f.strip.classList.contains('logo-paused'));
    if (observers) {
      const observer = f.observed.find(o => o.targets.has(f.strip));
      observer.emit(f.strip, false); assert(f.strip.classList.contains('logo-strip-idle'));
      observer.emit(f.strip, true); assert(!f.strip.classList.contains('logo-strip-idle'));
      assert(f.strip.classList.contains('logo-paused'));
    }
    f.toggle.handlers.click();
    assert.equal(f.toggle.attrs['aria-pressed'], 'false');
    assert(!f.strip.classList.contains('logo-paused'));
  }
});
check('all nine tags select one pressed button and its full explanation', () => {
  const f = fixture({ canvas: false });
  for (const i of [0, 8, 3, 1, 2, 4, 5, 6, 7, 0]) {
    f.tags[i].handlers.click();
    assert.deepEqual(f.tags.map(t => t.attrs['aria-pressed']), f.tags.map((_, index) => String(i === index)));
    assert.deepEqual(f.copies.map(c => c.hidden), f.copies.map((_, index) => i !== index));
  }
});
check('the hero rim pauses offscreen and the home header stays available', () => {
  const f = fixture({ canvas: false });
  assert(f.root.classList.contains('bar-on'));
  const observer = f.observed.find(o => o.targets.has(f.hero));
  observer.emit(f.hero, false); assert(f.hero.classList.contains('rim-paused'));
  observer.emit(f.hero, true); assert(!f.hero.classList.contains('rim-paused'));
  assert(!f.root.classList.contains('js-motion'));
});
check('rays paint after load and idle with capped DPR; only debounced resize redraws', () => {
  for (const [width, count, dpr] of [[1280, 72, 2], [375, 44, 1.5], [320, 44, 1.5], [768, 72, 2]]) {
    const f = fixture({ width });
    assert.equal(f.lines, 0); f.emit('load'); assert.equal(f.lines, 0); f.idle();
    assert.equal(f.lines, count); assert.equal(f.drawCount, 1);
    assert.equal(f.rays.width, Math.round(width * dpr)); assert.equal(f.rays.height, Math.round(900 * dpr));
    assert.equal(f.clears, 10, 'two fades and two feathered erasures per text block');
    for (let i = 0; i < 3; i++) f.emit('resize');
    assert.equal(f.timers.size, 1); assert.equal([...f.timers.values()][0].delay, 150);
    assert.equal(f.drawCount, 1); f.flush(); assert.equal(f.drawCount, 2); assert.equal(f.lines, count * 2);
  }
  const fallback = fixture({ idle: false, loaded: true, observers: false });
  assert.equal(fallback.lines, 0); fallback.flush(); assert.equal(fallback.lines, 72);
});
check('served pages have no reveals, tone overlays, sweeps or inline handlers', () => {
  function walk(folder) {
    for (const entry of readdirSync(folder, { withFileTypes: true })) {
      if (entry.name.startsWith('.') || ['tools', 'node_modules'].includes(entry.name)) continue;
      const url = new URL(entry.name + (entry.isDirectory() ? '/' : ''), folder);
      if (entry.isDirectory()) walk(url);
      else if (entry.name.endsWith('.html')) {
        const source = readFileSync(url, 'utf8');
        for (const token of ['statement-word', 'statement-pending', 'scroll-statement', 'motion-reveal', 'mark-sheen', 'band-ground', 'band-edge', 'section-tabs']) assert(!source.includes(token), url.pathname + ': ' + token);
        assert(!/\son[a-z]+\s*=/.test(source));
      }
    }
  }
  walk(new URL('../', import.meta.url));
});
console.log(passed + ' controller checks passed. Browser rendering is not tested.');
