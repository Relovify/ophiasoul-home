// Offline controller checks. This adapter does not measure browser layout.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const script = readFileSync(new URL('../assets/site.js', import.meta.url), 'utf8');
function node(attrs = {}) {
  const classes = new Set();
  return {
    attrs, handlers: {}, hidden: false, children: [], parentNode: null,
    classList: {
      contains: c => classes.has(c), add: c => classes.add(c), remove: c => classes.delete(c),
      toggle(c, on) { if (on) classes.add(c); else classes.delete(c); },
    },
    style: { values: {}, setProperty(k, v) { this.values[k] = v; } },
    hasAttribute(k) { return k in this.attrs; },
    getAttribute(k) { return this.attrs[k] ?? null; },
    setAttribute(k, v) { this.attrs[k] = v; },
    removeAttribute(k) { delete this.attrs[k]; },
    appendChild(child) { child.remove(); this.children.push(child); child.parentNode = this; },
    after(child) { child.remove(); this.parentNode.children.splice(this.parentNode.children.indexOf(this) + 1, 0, child); child.parentNode = this.parentNode; },
    remove() { if (this.parentNode) this.parentNode.children.splice(this.parentNode.children.indexOf(this), 1); this.parentNode = null; },
    addEventListener(event, fn) { this.handlers[event] = fn; },
  };
}
function fixture({ width = 1280, observers = true, idle = true, loaded = false, canvas = true, reduced = false } = {}) {
  const root = node({ 'data-home': 'true' }), hero = node(), toggle = node({ 'aria-pressed': 'false' });
  const strip = node(), row = node(), tags = [], copies = [], handlers = {}, observed = [], timers = new Map(), frames = new Map(), docHandlers = {};
  let rowWidth = 3031.22, fontReady, idleWork, timerId = 0, lines = 0, clears = 0, drawCount = 0, frameId = 0, now = 0, preferenceChanged;
  const preference = { matches: reduced, addEventListener(event, fn) { preferenceChanged = fn; } };
  let phoneChanged;
  const phone = { matches: width < 620, addEventListener(event, fn) { phoneChanged = fn; } };
  const tagHome = node(), tagsList = node(), tagPanel = node({ 'aria-live': 'polite' });
  tagHome.appendChild(tagsList); tagHome.appendChild(tagPanel);
  row.getBoundingClientRect = () => ({ width: rowWidth });
  strip.querySelector = selector => selector === '.logo-row' ? row : selector === '.logo-toggle' ? toggle : null;
  for (let i = 0; i < 9; i++) {
    tags.push(node({ 'data-tag': String(i), 'aria-pressed': String(i === 0) }));
    const tile = node(); tagsList.appendChild(tile); tile.appendChild(tags[i]);
    copies.push(node({ 'data-tag-copy': String(i) }));
  }
  const cards = ['time', 'flow', 'log'].map(kind => node({ 'data-outcome': kind }));
  const iconSections = [node(), node(), node()];
  const panels = cards.map(() => node());
  const buttons = cards.map((card, i) => node({ 'aria-controls': 'outcome-' + i, 'aria-expanded': 'true' }));
  const gradient = () => ({ addColorStop() {} });
  const context = {
    clearRect() {}, scale() {}, beginPath() {}, moveTo() {}, lineTo() { lines++; }, stroke() {},
    createRadialGradient: gradient, createLinearGradient: gradient,
    fillRect() { clears++; }, setTransform() {}, drawImage() { drawCount++; },
  };
  const rays = Object.assign(node(), { parentNode: hero, getContext: () => context });
  hero.clientWidth = width; hero.clientHeight = 900;
  hero.getBoundingClientRect = () => ({ top: 64, left: 0 });
  hero.querySelector = selector => selector === '.art-r71' ? null : ({ offsetLeft: width / 2, offsetTop: 64, offsetWidth: 240, offsetHeight: 240, offsetParent: hero, getBoundingClientRect: () => ({ top: 128, left: width / 2, width: 240, height: 240 }) });
  hero.querySelectorAll = () => Array.from({ length: 4 }, () => ({ offsetLeft: 24, offsetTop: 136, offsetWidth: 200, offsetHeight: 60, offsetParent: hero, getBoundingClientRect: () => ({ top: 200, left: 24, width: 200, height: 60 }) }));
  const doc = {
    currentScript: { src: 'file:///offline/assets/site.js' },
    documentElement: root, hidden: false, readyState: loaded ? 'complete' : 'loading',
    fonts: { ready: { then(fn) { fontReady = fn; } } },
    querySelector(selector) {
      if (selector === '[data-home] .slide.cover') return hero;
      if (selector === 'canvas.hero-rays' && canvas) return rays;
      return null;
    },
    getElementById(id) { return id === 'tagpanel' ? tagPanel : panels[Number(id.split('-')[1])]; },
    querySelectorAll(selector) {
      if (selector === '[data-home] #personas, [data-home] #nosotros, [data-home] #recorrido') return iconSections;
      if (selector === '.slide.layered') return [hero];
      if (selector === '[data-outcome]') return cards;
      if (selector === '.outcome-toggle') return buttons;
      if (selector === '.logo-strip') return [strip];
      if (selector === '[data-tag]') return tags;
      if (selector === '[data-tag-copy]') return copies;
      return [];
    },
    createElement(tag) { if (tag === 'li') return node(); assert.equal(tag, 'canvas'); return { getContext: () => context }; },
    addEventListener(event, fn) { (docHandlers[event] ??= []).push(fn); },
  };
  const win = {
    Path2D: class { moveTo() {} lineTo() {} arc() {} closePath() {} rect() {} },
    Image: class {
      constructor() { this._src = ''; this.onload = null; this.complete = false; this.naturalWidth = 0; this.naturalHeight = 0; }
      get src() { return this._src; }
      set src(value) {
        this._src = value;
        this.ready = Promise.resolve().then(() => {
          this.complete = true; this.naturalWidth = 616; this.naturalHeight = 736;
          if (this.onload) this.onload();
        });
      }
      decode() { return this.ready; }
    },
    innerHeight: 900, scrollY: 0, devicePixelRatio: 3,
    addEventListener(event, fn) { (handlers[event] ??= []).push(fn); },
    performance: { now: () => now },
    matchMedia: query => query === '(max-width: 619.98px)' ? phone : preference,
    requestAnimationFrame(fn) { frames.set(++frameId, fn); return frameId; },
    cancelAnimationFrame(id) { frames.delete(id); },
    setTimeout(fn, delay) { timers.set(++timerId, { fn, delay }); return timerId; },
    clearTimeout(id) { timers.delete(id); },
  };
  if (idle) win.requestIdleCallback = fn => { idleWork = fn; };
  if (observers) win.IntersectionObserver = class {
    constructor(callback) { this.callback = callback; this.targets = new Set(); observed.push(this); }
    observe(target) { this.targets.add(target); }
    unobserve(target) { this.targets.delete(target); }
    emit(target, on) { this.callback([{ target, isIntersecting: on }]); }
  };
  runInNewContext(script, { document: doc, window: win, URL });
  return {
    root, hero, strip, toggle, tags, copies, cards, iconSections, panels, buttons, rays, observed, timers, frames, tagHome, tagsList, tagPanel,
    phone(on) { phone.matches = on; phoneChanged(); },
    get lines() { return lines; }, get clears() { return clears; }, get drawCount() { return drawCount; },
    frame(time) { now = time; const work = [...frames.values()]; frames.clear(); work.forEach(fn => fn(time)); },
    hidden(on) { doc.hidden = on; (docHandlers.visibilitychange || []).forEach(fn => fn()); },
    reduce(on) { preference.matches = on; preferenceChanged(); },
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
    assert(f.tags[i].classList.contains('tag-selected'));
    const motionTimers = [...f.timers.values()].filter(timer => timer.delay === 580);
    assert.equal(motionTimers.length, 1, 'one selection motion cleanup remains after rapid picks');
    motionTimers[0].fn();
    assert(!f.tags[i].classList.contains('tag-selected'), 'release the motion class so hover can replay');
    assert.equal(f.tags[i].attrs['aria-pressed'], 'true', 'keep the selected tile wash and explanation');
    f.tags[i].handlers.click();
    assert(f.tags[i].classList.contains('tag-selected'), 'selecting the same tile can replay its motion');
  }
});
check('phone panels follow the pressed tile in reading order and sit below its two-column row', () => {
  for (const width of [320, 375, 619, 620, 768, 1280]) {
    const f = fixture({ width, canvas: false });
    assert.equal(f.tagPanel.parentNode === f.tagHome, width >= 620);
    for (const selected of [0, 1, 4, 7, 8]) {
      f.tags[selected].handlers.click();
      f.phone(true);
      const tile = f.tags[selected].parentNode, slot = f.tagPanel.parentNode;
      assert.equal(f.tagsList.children[f.tagsList.children.indexOf(tile) + 1], slot);
      assert.equal(slot.parentNode, f.tagsList);
      assert.equal(slot.style.gridRow, String(Math.floor(selected / 2) + 2));
      assert.equal(f.tagPanel.attrs.tabindex, '0');
      assert.equal(f.tagPanel.attrs['aria-live'], 'polite');
      for (const [index, tag] of f.tags.entries()) {
        const row = Math.floor(index / 2);
        assert.equal(tag.parentNode.style.gridRow, String(row + 1 + (row > Math.floor(selected / 2) ? 1 : 0)));
        assert.equal(tag.parentNode.style.gridColumn, String(index % 2 + 1));
      }
      assert.equal(f.tagsList.children.length, 10);
      f.phone(false);
      assert.equal(f.tagPanel.parentNode, f.tagHome);
      assert.equal(f.tagPanel.attrs.tabindex, undefined);
      assert.equal(f.tagsList.children.length, 9);
      assert(f.tags.every(tag => tag.parentNode.style.gridRow === '' && tag.parentNode.style.gridColumn === ''));
    }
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
check('rays draw after load and idle, cap DPR and debounce resize at every required width', () => {
  for (const [width, count, dpr] of [[1280, 72, 2], [375, 44, 1.5], [320, 44, 1.5], [768, 72, 2]]) {
    const f = fixture({ width });
    assert.equal(f.lines, 0); f.emit('load'); assert.equal(f.lines, 0); f.idle();
    assert.equal(f.lines, count); assert.equal(f.drawCount, 1);
    assert.equal(f.rays.width, Math.round(width * dpr)); assert.equal(f.rays.height, Math.round(900 * dpr));
    assert(f.clears >= 10, 'mask retains fades and two feathered erasures per text block');
    for (let i = 0; i < 3; i++) f.emit('resize');
    assert.equal(f.timers.size, 2);
    assert.deepEqual([...f.timers.values()].map(timer => timer.delay).sort((a, b) => a - b), [150, 580]);
    assert.equal(f.drawCount, 1); f.flush(); assert.equal(f.drawCount, 2); assert.equal(f.lines, count * 2);
  }
  const fallback = fixture({ idle: false, loaded: true, observers: false });
  assert.equal(fallback.lines, 0); fallback.flush(); assert.equal(fallback.lines, 72);
});
check('rays cap at 30 fps and cancel frames offscreen, in hidden tabs and under reduced motion', () => {
  const f = fixture({ loaded: true }); f.idle();
  assert.equal(f.frames.size, 1);
  f.frame(16); assert.equal(f.drawCount, 1);
  f.frame(34); assert.equal(f.drawCount, 2);
  f.frame(66); assert.equal(f.drawCount, 2);
  f.frame(68); assert.equal(f.drawCount, 3);
  const observer = f.observed.filter(o => o.targets.has(f.hero)).at(-1);
  observer.emit(f.hero, false); assert.equal(f.frames.size, 0);
  observer.emit(f.hero, true); assert.equal(f.frames.size, 1);
  f.hidden(true); assert.equal(f.frames.size, 0); assert(f.hero.classList.contains('rim-paused'));
  f.hidden(false); assert.equal(f.frames.size, 1);
  f.reduce(true); assert.equal(f.frames.size, 0); const draws = f.drawCount;
  f.frame(100); assert.equal(f.drawCount, draws);
  f.hidden(true); f.hidden(false); assert.equal(f.frames.size, 0);
  f.reduce(false); assert.equal(f.frames.size, 1);
  const reduced = fixture({ reduced: true, loaded: true }); reduced.idle();
  assert.equal(reduced.drawCount, 1); assert.equal(reduced.frames.size, 0);
});
check('outcome buttons toggle panels and each viewport sequence runs once', () => {
  for (const observers of [true, false]) {
    const f = fixture({ canvas: false, observers });
    for (let i = 0; i < 3; i++) {
      assert(f.panels[i].hidden); assert.equal(f.buttons[i].attrs['aria-expanded'], 'false');
      f.buttons[i].handlers.click(); assert(!f.panels[i].hidden);
      assert.equal(f.buttons[i].attrs['aria-expanded'], 'true');
      f.buttons[i].handlers.click(); assert(f.panels[i].hidden);
      if (observers) {
        const observer = f.observed.find(o => o.targets.has(f.cards[i]));
        observer.emit(f.cards[i], false); assert(!f.cards[i].classList.contains('outcome-play'));
        observer.emit(f.cards[i], true); assert(!observer.targets.has(f.cards[i]));
      }
      assert(f.cards[i].classList.contains('outcome-play'));
    }
  }
});
check('home icon strokes draw once on entry and stay complete without motion or observers', () => {
  for (const reduced of [false, true]) {
    for (const observers of [false, true]) {
      const f = fixture({ canvas: false, reduced, observers });
      for (const section of f.iconSections) {
        assert(!section.classList.contains('icons-enter'));
        const observer = f.observed.find(o => o.targets.has(section));
        if (reduced || !observers) { assert.equal(observer, undefined); continue; }
        observer.emit(section, false); assert(!section.classList.contains('icons-enter'));
        observer.emit(section, true); assert(section.classList.contains('icons-enter'));
        assert(!observer.targets.has(section), 'completed sections are no longer observed');
      }
    }
  }
});
check('served pages have no reveals, tone overlays or inline handlers', () => {
  function walk(folder) {
    for (const entry of readdirSync(folder, { withFileTypes: true })) {
      if (entry.name.startsWith('.') || ['tools', 'node_modules'].includes(entry.name)) continue;
      const url = new URL(entry.name + (entry.isDirectory() ? '/' : ''), folder);
      if (entry.isDirectory()) walk(url);
      else if (entry.name.endsWith('.html')) {
        const source = readFileSync(url, 'utf8');
        for (const token of ['statement-word', 'statement-pending', 'scroll-statement', 'motion-reveal', 'band-ground', 'band-edge', 'section-tabs']) assert(!source.includes(token), url.pathname + ': ' + token);
        assert(!/\son[a-z]+\s*=/.test(source));
      }
    }
  }
  walk(new URL('../', import.meta.url));
});
console.log(passed + ' controller checks passed. Browser rendering is not tested.');
