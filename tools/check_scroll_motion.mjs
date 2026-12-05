// Offline controller checks. The DOM adapter does not render CSS or view timelines.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const script = readFileSync(new URL('../assets/site.js', import.meta.url), 'utf8');
function node(names = '', top = 1200, height = 100) {
  const classes = new Set(names.split(' '));
  return {
    id: '', attrs: {}, children: [], rect: { top, bottom: top + height, height },
    classList: {
      contains: c => classes.has(c), add: c => classes.add(c), remove: c => classes.delete(c),
      toggle: (c, on) => on ? classes.add(c) : classes.delete(c),
    },
    style: { values: {}, setProperty(k, v) { this.values[k] = v; } },
    matches(selector) { return selector.split(',').some(s => s.trim() === 'ol.steps > li' ? classes.has('step') : classes.has(s.trim().slice(1))); },
    closest(selector) { return this.matches(selector) ? this : this.parent?.closest(selector) ?? null; },
    getBoundingClientRect() { return this.rect; },
    getAttribute(k) { return this.attrs[k] ?? null; },
    setAttribute(k, v) { this.attrs[k] = v; }, removeAttribute(k) { delete this.attrs[k]; },
  };
}

function fixture({ reduced = false, observers = true, timeline = false } = {}) {
  const root = node(), heading = node(), statement = node('statement');
  statement.id = 'h-personas';
  const steps = [node('step'), node('step'), node('step')], diagram = node('flow-diagram'), hero = node('cover-mark');
  hero.children = [node('mark-sheen')];
  const staticHero = node('cover-mark');
  const band = node('scroll-band', 1400, 3000), entry = node('band-edge'), exit = node('band-edge');
  entry.parent = exit.parent = band;
  const tabs = node('section-tabs', 0, 48), bar = node('bar', 0, 64);
  const sections = [node(), node(), band];
  sections.forEach((s, i) => { s.id = 'section-' + i; });
  const links = sections.map(s => { const link = node(); link.attrs.href = '#' + s.id; return link; });
  const row = node(); row.rect = { left: 0, right: 300 }; row.scrollLeft = 0;
  links.forEach((link, i) => { link.getBoundingClientRect = () => ({ left: i * 240 - row.scrollLeft, right: (i + 1) * 240 - row.scrollLeft }); });
  tabs.querySelectorAll = () => links;
  tabs.querySelector = () => row;
  const handlers = {}, observed = [], preference = { matches: reduced, addEventListener(event, fn) { this.change = fn; } };
  const win = {
    innerHeight: 1000, scrollY: 0, matchMedia: () => preference,
    CSS: { supports: () => timeline }, requestAnimationFrame: fn => fn(),
    addEventListener(event, fn) { (handlers[event] ??= []).push(fn); },
  };
  if (observers) win.IntersectionObserver = class {
    constructor(callback, options) { this.callback = callback; this.options = options; this.targets = new Set(); observed.push(this); }
    observe(target) { this.targets.add(target); }
    unobserve(target) { this.targets.delete(target); }
    disconnect() { this.targets.clear(); }
    emit(target, on = true, ratio = 1) { this.callback([{ target, isIntersecting: on, intersectionRatio: ratio }]); }
  };
  const doc = {
    documentElement: root, addEventListener() {},
    getElementById: id => sections.find(s => s.id === id),
    querySelector: s => s === '.section-tabs' ? tabs : s === '.bar' ? bar : null,
    querySelectorAll(s) {
      if (s.includes(':has(')) throw new SyntaxError('Unsupported selector');
      if (s === '.slide:not(.cover)') return [{ querySelectorAll: () => [heading, statement, ...steps] }];
      if (s.startsWith('.flow-diagram,')) return [diagram, hero, staticHero];
      if (s === '.scroll-band, .band-edge') return [band, entry, exit];
      if (s.startsWith('.motion-reveal,')) return [heading, statement, ...steps];
      return [];
    },
  };
  runInNewContext(script, { document: doc, window: win });
  return { root, steps, statement, band, entry, exit, hero, staticHero, diagram, tabs, row, links, sections, win, observed,
    reveal: observed.find(o => o.options.threshold === .15),
    loops: observed.find(o => o.targets.has(diagram)),
    tone: observed.find(o => o.targets.has(entry)),
    navigation: () => observed.filter(o => o.options.rootMargin).at(-1),
    reduce(on) { preference.matches = on; preference.change(); },
    resize(height) { win.innerHeight = height; handlers.resize.forEach(fn => fn()); },
  };
}

let passed = 0;
function check(name, run) { run(); passed++; console.log('PASS ' + name); }

check('three steps use 180 ms spacing; the personas heading stays static', () => {
  const f = fixture();
  assert.deepEqual(f.steps.map(s => s.style.values['--motion-delay']), ['0ms', '180ms', '360ms']);
  assert(!f.statement.classList.contains('motion-reveal'));
  assert(!f.reveal.targets.has(f.statement));
});

check('served pages contain no word reveal markup', () => {
  const root = new URL('../', import.meta.url);
  const config = readFileSync(new URL('_config.yml', root), 'utf8');
  const block = config.match(/^exclude:\s*\n((?:[ \t]+.*\n|\s*\n)*)/m)?.[1] || '';
  const excludes = block.split('\n').map(line => line.match(/^\s+-\s+([^#]+)/)?.[1]?.trim().replace(/^['"]|['"]$/g, '')).filter(Boolean);
  function walk(folder, prefix = '') {
    for (const entry of readdirSync(folder, { withFileTypes: true })) {
      const name = prefix + entry.name;
      if (entry.name.startsWith('.') || excludes.some(excluded => name === excluded || name.startsWith(excluded + '/'))) continue;
      const url = new URL(entry.name + (entry.isDirectory() ? '/' : ''), folder);
      if (entry.isDirectory()) walk(url, name + '/');
      else if (entry.name.endsWith('.html')) {
        const source = readFileSync(url, 'utf8');
        for (const token of ['statement-word', 'statement-pending', 'scroll-statement']) assert(!source.includes(token), name + ': ' + token);
      }
    }
  }
  walk(root);
});

check('flow and approved hero loops pause when they leave the viewport', () => {
  const f = fixture();
  assert(!f.loops.targets.has(f.staticHero), 'marks without a direct sheen child stay unobserved');
  for (const target of [f.diagram, f.hero]) {
    assert(!target.classList.contains('loop-in-view'));
    f.loops.emit(target);
    assert(target.classList.contains('loop-in-view'));
    f.loops.emit(target, false, 0);
    assert(!target.classList.contains('loop-in-view'));
  }
});

check('fallback band has 51 thresholds and handles entry, exit and jumps across tall sections', () => {
  const f = fixture();
  assert.equal(f.tone.options.threshold.length, 51);
  assert.equal(f.tone.options.threshold[0], 0);
  assert.equal(f.tone.options.threshold.at(-1), 1);
  for (const height of [1000, 3000, 10000]) {
    for (const [top, expected] of [[1200, 0], [1000, 0], [900, .5], [800, 1], [0, 1], [200 - height, 1], [100 - height, .5], [-height, 0]]) {
      f.band.rect = { top, bottom: top + height, height };
      // Either edge or the section itself can cause an update after a scroll jump.
      for (const target of [f.entry, f.exit, f.band]) {
        f.tone.emit(target);
        assert.equal(f.band.style.values['--band-opacity'], expected);
      }
    }
  }
});

check('CSS view timelines avoid the observer opacity fallback', () => {
  const f = fixture({ timeline: true });
  assert.equal(f.tone, undefined);
  assert(!('--band-opacity' in f.band.style.values));
});

check('reduced motion and missing observers leave content in its final state', () => {
  for (const options of [{ reduced: true }, { observers: false }]) {
    const f = fixture(options);
    assert(!f.root.classList.contains('js-motion'));
    assert(!f.statement.classList.contains('motion-reveal'));
  }
  const f = fixture();
  f.reduce(true);
  assert(!f.root.classList.contains('js-motion'));
  assert(!f.statement.classList.contains('motion-reveal'));
  assert(f.steps.every(s => s.classList.contains('motion-visible')));
  f.reduce(false);
  assert(f.root.classList.contains('js-motion'));
  assert(!f.observed.filter(o => o.options.threshold === .15).at(-1).targets.has(f.statement));
});

check('section tabs select exactly one location and rebuild the reading line on resize', () => {
  const f = fixture();
  assert.equal(f.navigation().options.rootMargin, '-112px 0px -887px 0px');
  for (const section of [f.sections[0], f.sections[2], f.sections[1]]) {
    f.navigation().emit(section);
    assert.equal(f.links.filter(l => l.attrs['aria-current']).length, 1);
    const current = f.links.find(l => l.attrs['aria-current']);
    assert.equal(current.attrs.href, '#' + section.id);
    assert(current.getBoundingClientRect().left >= 0);
    assert(current.getBoundingClientRect().right <= 300);
  }
  const old = f.navigation();
  f.resize(500);
  assert.equal(old.targets.size, 0);
  assert.equal(f.navigation().options.rootMargin, '-112px 0px -387px 0px');
  assert.equal(f.navigation().targets.size, 3);
  f.resize(80);
  assert.equal(f.navigation().options.rootMargin, '-78px 0px -1px 0px');
});

console.log(`${passed} scroll behavior checks passed. Browser rendering is not tested.`);
