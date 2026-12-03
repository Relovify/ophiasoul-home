// Offline behavior checks. The DOM adapter models form constraints; it is not a rendering test.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { fileURLToPath } from 'node:url';

const root = new URL('../', import.meta.url);
const script = readFileSync(new URL('assets/site.js', root), 'utf8');
const attrs = source => Object.fromEntries([...source.matchAll(/([\w:-]+)(?:="([^"]*)")?/g)].map(m => [m[1], m[2] ?? '']));
const classes = names => {
  const all = new Set(names.split(/\s+/));
  return { contains: name => all.has(name), add: name => all.add(name), remove: name => all.delete(name), toggle: (name, on) => on ? all.add(name) : all.delete(name) };
};

function input(attributes) {
  const el = {
    attributes, id: attributes.id, type: attributes.type, value: attributes.value,
    name: attributes.name, disabled: 'disabled' in attributes, checked: 'checked' in attributes,
    classList: classes(attributes.class || ''), style: { setProperty() {} }, badInput: false,
    hasAttribute(name) { return name in this.attributes; },
    getAttribute(name) { return this.attributes[name] ?? null; },
    setAttribute(name, value) { this.attributes[name] = value; },
    matches(selector) { return selector === 'input'; },
    get validity() {
      if (this.disabled || this.type !== 'number') return { valid: true };
      const n = Number(this.value), step = Number(this.step), base = Number(this.min || 0);
      const aligned = !step || Math.abs((n - base) / step - Math.round((n - base) / step)) < 1e-7;
      return { valid: !this.badInput && this.value !== '' && Number.isFinite(n) &&
        (!this.hasAttribute('min') || n >= Number(this.min)) &&
        (!this.hasAttribute('max') || n <= Number(this.max)) && aligned };
    },
    get validationMessage() { return this.validity.valid ? '' : 'Native constraint validation message'; },
  };
  for (const key of ['min', 'max', 'step']) {
    Object.defineProperty(el, key, { get: () => attributes[key], set: value => { attributes[key] = value; } });
  }
  return el;
}

function fixture(lang = 'es', fail = '', reduced = null) {
  const source = readFileSync(new URL(lang === 'es' ? 'caio.html' : 'en/caio.html', root), 'utf8');
  const controls = [...source.matchAll(/<input\b([^>]+)>/g)].map(m => input(attrs(m[1])));
  const elements = new Map(controls.filter(c => c.id).map(c => [c.id, c]));
  for (const match of source.matchAll(/<(?:span|path)\b([^>]+)>/g)) {
    const a = attrs(match[1]);
    if (a.id) elements.set(a.id, { textContent: '', ...a });
  }
  const segment = { id: 'company-segment', value: 'mid', disabled: true };
  elements.set(segment.id, segment);
  elements.set('mid-definition', { hidden: false });
  elements.set('company-sample', { textContent: '' });
  const currencyLabels = [{ textContent: 'MXN' }];
  const output = { hidden: false }, handlers = {};
  const calcAttrs = attrs(source.match(/<div class="calc dash sample-calc"([^>]+)>/)[1]);
  const calc = {
    getAttribute: key => calcAttrs[key]?.replaceAll('&quot;', '"').replaceAll('&#x27;', "'").replaceAll('&amp;', '&') ?? null,
    setAttribute: (key, value) => { calcAttrs[key] = value; },
    style: { setProperty() {} },
    addEventListener: (event, handler) => { handlers[event] = handler; },
    querySelectorAll: selector => selector === 'input, select' ? [...controls, segment] : selector === '.cur' ? currencyLabels : [],
    querySelector: selector => selector === '.dash-out' ? output : { setAttribute() {} },
  };
  const html = { lang, classList: classes('') }, windowHandlers = {};
  const frames = new Map();
  let frameId = 0, preferenceChanged;
  const preference = { matches: reduced, addEventListener: (event, handler) => { preferenceChanged = handler; } };
  const win = { scrollY: 0, innerHeight: 900, addEventListener: (event, handler) => { windowHandlers[event] = handler; }, requestAnimationFrame: fn => fn() };
  if (reduced !== null) {
    win.matchMedia = () => preference;
    win.requestAnimationFrame = fn => { frames.set(++frameId, fn); return frameId; };
    win.cancelAnimationFrame = id => frames.delete(id);
  }
  const doc = {
    addEventListener() {},
    documentElement: html,
    getElementById: id => elements.get(id),
    querySelector: selector => selector === '.calc' ? calc : selector === '[data-slide]' ? {
      getBoundingClientRect() { if (fail === 'header') throw Error('controller unavailable'); return { bottom: 900 - win.scrollY }; },
    } : null,
    querySelectorAll(selector) {
      if (selector.includes(':has(')) throw new SyntaxError('Unsupported selector');
      return [];
    },
  };
  const context = { document: doc, window: win, Intl: fail === 'calculator' ? { NumberFormat() { throw Error('formatter unavailable'); } } : Intl };
  return {
    controls, segment, elements, output, html, win, frames, currencyLabels,
    run() { runInNewContext(script, context, { filename: fileURLToPath(new URL('assets/site.js', root)) }); },
    set(id, value) { const target = elements.get(id); target.value = value; handlers.input({ target }); },
    select(value) { segment.value = value; handlers.change({ target: segment }); },
    scroll(y) { win.scrollY = y; windowHandlers.scroll(); },
    currency(code) { const target = controls.find(c => c.type === 'radio' && c.value === code); target.checked = true; handlers.change({ target }); },
    result(id) { return elements.get('r-' + id).textContent; },
    frame(time) { const pending = [...frames.values()]; frames.clear(); pending.forEach(fn => fn(time)); },
    reduce(on) { preference.matches = on; preferenceChanged(); },
    print() { windowHandlers.beforeprint(); },
  };
}

let passed = 0;
function check(name, test) {
  test();
  passed += 1;
  console.log('PASS ' + name);
}

const expected = {
  micro: [473, 57053, 75, 9624, 115493],
  small: [939, 168656, 150, 28675, 344099],
  mid: [7378, 1243317, 1203, 204135, 2449624],
  enterprise: [60500, 12266145, 9843, 2014641, 24175687],
};
for (const lang of ['es', 'en']) {
  const locale = lang === 'es' ? 'es-MX' : 'en-US';
  const money = (value, cur = 'MXN') => cur + '\u00a0' + new Intl.NumberFormat(locale, { maximumFractionDigits: 0 }).format(Math.round(value));
  check(lang + ': defaults and all four segments match the brief', () => {
    const f = fixture(lang);
    assert(f.controls.every(c => c.disabled));
    assert(f.segment.disabled);
    f.run();
    assert(f.controls.every(c => !c.disabled));
    assert.equal(f.segment.disabled, false);
    for (const [segment, totals] of Object.entries(expected)) {
      f.select(segment);
      assert.equal(f.result('technicalHours'), totals[0].toLocaleString(locale) + ' h');
      assert.equal(f.result('technicalValue'), money(totals[1]));
      assert.equal(f.result('savedHours'), totals[2].toLocaleString(locale) + ' h');
      assert.equal(f.result('savedValue'), money(totals[3]));
      assert.equal(f.result('annualValue'), money(totals[4]));
      assert.equal(f.elements.get('mid-definition').hidden, segment !== 'mid');
      assert.equal(f.output.hidden, false);
    }
  });
  check(lang + ': currencies convert costs, sample sales and all unrounded totals', () => {
    const f = fixture(lang); f.run();
    for (const segment of Object.keys(expected)) {
      f.select(segment);
      const source = JSON.parse(readFileSync(new URL(lang === 'es' ? 'caio.html' : 'en/caio.html', root), 'utf8')
        .match(/data-model="([^"]+)"/)[1].replaceAll('&quot;', '"').replaceAll('&#x27;', "'").replaceAll('&amp;', '&'));
      const c = source.companies[segment];
      const technical = c.people.reduce((v, n, i) => v + n * 195.3 * source.departments[i][1] * c.costs[i], 0);
      const saved = c.people.reduce((v, n, i) => v + n * 195.3 * source.departments[i][2] * c.costs[i], 0);
      f.currency('USD');
      assert.equal(f.result('technicalValue'), money(technical / 18.9643, 'USD'));
      assert.equal(f.result('savedValue'), money(saved / 18.9643, 'USD'));
      assert.equal(f.result('annualValue'), money(saved * 12 / 18.9643, 'USD'));
      assert.equal(Number(f.elements.get('f-cost-0').value), c.costs[0] / 18.9643);
      assert(f.elements.get('company-sample').textContent.includes(money(c.salesMxn / 18.9643, 'USD')));
      assert(f.currencyLabels.every(c => c.textContent === 'USD'));
      // Segment changes must reset in the current currency.
      f.select(segment);
      assert.equal(Number(f.elements.get('f-cost-0').value), c.costs[0] / 18.9643);
      for (let i = 0; i < 20; i++) { f.currency('MXN'); f.currency('USD'); }
      f.currency('MXN');
      assert.equal(Number(f.elements.get('f-cost-0').value), c.costs[0]);
      assert.equal(f.result('savedValue'), money(expected[segment][3]));
      assert.equal(f.result('annualValue'), money(expected[segment][4]));
    }
  });
  check(lang + ': fractional staff and editable USD costs retain precision across switches', () => {
    const f = fixture(lang); f.run();
    f.set('f-people-0', '15.5');
    assert.equal(f.elements.get('f-people-0').getAttribute('aria-invalid'), 'false');
    assert.equal(f.elements.get('row-saved-0').textContent, '212 h');
    f.currency('USD');
    f.set('f-cost-0', '10.25');
    const final = f.result('annualValue');
    f.currency('MXN'); f.currency('USD');
    assert.equal(Number(f.elements.get('f-cost-0').value), 10.25);
    assert.equal(f.result('annualValue'), final);
    f.select('mid');
    assert.equal(f.elements.get('f-people-0').value, '15');
    assert.equal(Number(f.elements.get('f-cost-0').value), 365 / 18.9643);
  });
  check(lang + ': zero staff and costs are valid; invalid entries hide stale totals and recover', () => {
    const f = fixture(lang); f.run();
    for (const id of ['f-people-0', 'f-cost-0']) {
      for (const value of ['', '-0.5', 'invalid', ...(id.includes('people') ? ['0.25'] : [])]) {
        f.set(id, value);
        assert.equal(f.elements.get(id).getAttribute('aria-invalid'), 'true');
        assert.equal(f.output.hidden, true);
        assert.equal(f.elements.get('row-saved-0').textContent, '—');
      }
      f.set(id, '0');
      assert.equal(f.output.hidden, false);
      assert.equal(f.elements.get(id).getAttribute('aria-invalid'), 'false');
    }
    for (let i = 0; i < 7; i++) f.set('f-people-' + i, '0');
    assert.equal(f.result('savedHours'), '0 h');
    assert.equal(f.result('savedValue'), money(0));
    assert.equal(f.result('technicalValue'), money(0));
    f.select('mid');
    assert.equal(f.result('savedHours'), '1,203 h');
    assert.equal(f.elements.get('row-saved-3').textContent, '191 h');
  });
  check(lang + ': existing count timing and accessible final values stay intact', () => {
    const f = fixture(lang, '', false); f.run();
    assert.equal(f.frames.size, 0);
    f.set('f-people-0', '30');
    assert.equal(f.elements.get('final-r-savedHours').textContent, '1,408 h');
    assert.equal(f.result('savedHours'), '1,203 h');
    assert.equal(f.elements.get('r-savedHours')['aria-hidden'], 'true');
    assert.equal(f.elements.get('final-r-savedHours')['aria-live'], 'polite');
    f.frame(0); f.frame(300);
    assert.equal(f.result('savedHours'), '1,382 h');
    f.frame(600);
    assert.equal(f.result('savedHours'), '1,408 h');
    assert.equal(f.frames.size, 0);
    f.currency('USD'); f.frame(601); f.frame(901);
    f.currency('MXN'); f.frame(902); f.frame(1502);
    assert.equal(f.result('savedValue'), money(278984.097));
    assert.equal(f.frames.size, 0);
  });
}
check('calculator failure leaves controls disabled', () => {
  const f = fixture('es', 'calculator');
  assert.throws(() => f.run());
  assert(f.controls.every(c => c.disabled));
  assert(f.segment.disabled);
});
check('header is opt-in after successful initialization and follows scrolling', () => {
  const f = fixture(); f.run();
  assert.equal(f.html.classList.contains('header-ready'), true);
  assert.equal(f.html.classList.contains('bar-on'), false);
  f.scroll(950);
  assert.equal(f.html.classList.contains('bar-on'), true);
});
check('header initialization failure never enables hiding', () => {
  const f = fixture('es', 'header');
  assert.throws(() => f.run());
  assert.equal(f.html.classList.contains('header-ready'), false);
});
check('reduced motion and print finish existing counts immediately', () => {
  const still = fixture('es', '', true); still.run(); still.set('f-people-0', '30');
  assert.equal(still.result('savedHours'), '1,408 h');
  assert.equal(still.frames.size, 0);
  const moving = fixture('es', '', false); moving.run(); moving.set('f-people-0', '30');
  moving.frame(0); moving.frame(100); moving.reduce(true);
  assert.equal(moving.result('savedHours'), '1,408 h');
  assert.equal(moving.frames.size, 0);
  moving.reduce(false); moving.set('f-people-0', '15');
  assert(moving.frames.size > 0);
  moving.print();
  assert.equal(moving.result('savedHours'), '1,203 h');
  assert.equal(moving.frames.size, 0);
});

function motionFixture({ reduced = false, observer = true, broken = false } = {}) {
  const node = (kind, top) => ({
    kind, classList: classes(kind), style: { values: {}, setProperty(k, v) { this.values[k] = v; } }, handlers: {}, children: [],
    getBoundingClientRect: () => ({ top, bottom: top + 100 }),
    closest(selector) { return this.classList.contains(selector.slice(1)) ? this : null; },
    matches(selector) { return selector.split(',').some(s => s.trim() === ':focus-visible' || this.classList.contains(s.trim().slice(1))); },
    addEventListener(event, handler) { this.handlers[event] = handler; },
    appendChild(child) { this.children.push(child); }, setAttribute() {},
  });
  const above = node('heading', 100), below = node('heading', 1100), card = node('card', 1200),
    tick = node('tick', 1300), divider = node('wrap', 1400), button = node('cta', 100);
  const all = [above, below, card, tick, divider, button];
  const root = { classList: classes('') }, observed = new Set(), docHandlers = {}, queries = [];
  let callback, preferenceChanged, threshold;
  const preference = { matches: reduced, addEventListener(event, handler) { preferenceChanged = handler; } };
  const win = { scrollY: 0, innerHeight: 900, addEventListener() {}, matchMedia: () => preference };
  if (observer) win.IntersectionObserver = class {
    constructor(fn, options) { if (broken) throw Error('observer unavailable'); callback = fn; threshold = options.threshold; }
    observe(el) { observed.add(el); } unobserve(el) { observed.delete(el); } disconnect() { observed.clear(); }
  };
  const doc = {
    documentElement: root, querySelector: () => null,
    createElement: () => node('', 0), addEventListener(event, handler) { docHandlers[event] = handler; },
    querySelectorAll(selector) {
      queries.push(selector);
      if (selector === '.slide:not(.cover)') return [{ querySelectorAll: () => [above, below, card] }];
      if (selector.startsWith('.tick,')) return [tick, divider];
      if (selector === '.cta') return [button];
      if (selector.startsWith('.motion-reveal,')) return all.filter(el => ['motion-reveal', 'motion-line', 'motion-divider'].some(c => el.classList.contains(c)));
      if (selector === '.motion-shining') return all.filter(el => el.classList.contains('motion-shining'));
      return [];
    },
  };
  runInNewContext(script, { document: doc, window: win });
  return { root, above, below, card, tick, divider, button, observed, threshold, queries,
    enter(el, ratio = 0.15) { callback([{ target: el, isIntersecting: true, intersectionRatio: ratio }]); },
    reduce(on) { preference.matches = on; preferenceChanged(); },
    focus(el) { docHandlers.focusin({ target: el }); },
  };
}
check('reveals skip the cover and above-fold content; cards start their own stagger; entries reveal once', () => {
  const f = motionFixture();
  assert(f.root.classList.contains('js-motion'));
  assert(f.queries.includes('.slide:not(.cover)'));
  assert(!f.above.classList.contains('motion-reveal'));
  assert(f.below.classList.contains('motion-reveal'));
  assert.equal(f.below.style.values['--motion-delay'], '0ms');
  assert.equal(f.card.style.values['--motion-delay'], '0ms');
  assert.equal(f.threshold, 0.15);
  f.enter(f.below, 0.14); assert(!f.below.classList.contains('motion-visible'));
  f.enter(f.below); assert(f.below.classList.contains('motion-visible')); assert(!f.observed.has(f.below));
  f.enter(f.tick); f.enter(f.divider);
  assert(f.tick.classList.contains('motion-visible')); assert(f.divider.classList.contains('motion-visible'));
  f.focus(f.card); assert(f.card.classList.contains('motion-visible')); assert(!f.observed.has(f.card));
});
check('missing or failed observers and reduced motion never enable hidden starting states', () => {
  for (const options of [{ observer: false }, { broken: true }, { reduced: true }]) {
    assert(!motionFixture(options).root.classList.contains('js-motion'));
  }
  const f = motionFixture(); f.reduce(true);
  assert(!f.root.classList.contains('js-motion')); assert.equal(f.observed.size, 0);
  assert(f.below.classList.contains('motion-visible'));
  f.reduce(false); assert(f.root.classList.contains('js-motion'));
  assert(!f.observed.has(f.below), 'reveals do not replay after a preference change');
});
check('button shine handles hover, focus and tap as one pass and clears on reduced motion', () => {
  const f = motionFixture(), b = f.button;
  assert.equal(b.children.length, 1);
  for (const [event, data] of [['pointerenter', { pointerType: 'mouse' }], ['focus', {}], ['pointerdown', { pointerType: 'touch' }]]) {
    b.handlers[event](data); assert(b.classList.contains('motion-shining'));
    b.children[0].handlers.animationend(); assert(!b.classList.contains('motion-shining'));
  }
  b.handlers.pointerdown({}); f.reduce(true); assert(!b.classList.contains('motion-shining'));
  b.handlers.pointerdown({}); assert(!b.classList.contains('motion-shining'));
});
console.log(`${passed} behavior checks passed. Browser rendering and native validation UI are not tested.`);
