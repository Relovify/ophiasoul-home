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
  const sourcesId = lang === 'en' ? 'sources' : 'fuentes';
  const summary = { focus() { doc.activeElement = summary; } };
  const sources = { open: false, querySelector: selector => selector === 'summary' ? summary : null };
  const linkHandlers = {};
  const sourcesLink = { addEventListener: (event, handler) => { linkHandlers[event] = handler; } };
  elements.set(sourcesId, sources);
  const currencyLabels = [{ textContent: 'MXN' }];
  const output = { hidden: false }, handlers = {};
  const calcAttrs = attrs(source.match(/<div class="calc dash sample-calc"([^>]+)>/)[1]);
  const calc = {
    getAttribute: key => calcAttrs[key]?.replaceAll('&quot;', '"').replaceAll('&#x27;', "'").replaceAll('&amp;', '&') ?? null,
    setAttribute: (key, value) => { calcAttrs[key] = value; },
    style: { setProperty() {} },
    addEventListener: (event, handler) => { handlers[event] = handler; },
    querySelectorAll: selector => selector === 'input, select' ? [...controls, segment] : selector === '.cur' ? currencyLabels : selector === 'input[name="moneda"]' ? controls.filter(c => c.type === 'radio') : [],
    querySelector: selector => selector === '.dash-out' ? output : { setAttribute() {} },
  };
  const html = { lang, classList: classes('') }, windowHandlers = {};
  const frames = new Map();
  let frameId = 0, preferenceChanged;
  const preference = { matches: reduced, addEventListener: (event, handler) => { preferenceChanged = handler; } };
  const win = { location: { hash: '' }, scrollY: 0, innerHeight: 900, addEventListener: (event, handler) => { (windowHandlers[event] ??= []).push(handler); }, requestAnimationFrame: fn => fn() };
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
      if (selector === 'a[href="#' + sourcesId + '"]') return [sourcesLink];
      return [];
    },
  };
  const context = { document: doc, window: win, Intl: fail === 'calculator' ? { NumberFormat() { throw Error('formatter unavailable'); } } : Intl };
  return {
    controls, segment, elements, output, html, win, frames, currencyLabels, sources, summary, doc,
    restoreControls(saved) {
      segment.value = saved.segment.value;
      saved.controls.forEach((control, i) => {
        controls[i].value = control.value;
        controls[i].checked = control.checked;
      });
    },
    run() { runInNewContext(script, context, { filename: fileURLToPath(new URL('assets/site.js', root)) }); },
    set(id, value) { const target = elements.get(id); target.value = value; handlers.input({ target }); },
    select(value) { segment.value = value; handlers.change({ target: segment }); },
    scroll(y) { win.scrollY = y; this.emit('scroll'); },
    currency(code) { const target = controls.find(c => c.type === 'radio' && c.value === code); controls.filter(c => c.type === 'radio').forEach(c => { c.checked = c === target; }); handlers.change({ target }); },
    result(id) { return elements.get('r-' + id).textContent; },
    frame(time) { const pending = [...frames.values()]; frames.clear(); pending.forEach(fn => fn(time)); },
    reduce(on) { preference.matches = on; preferenceChanged(); },
    emit(event) { windowHandlers[event].forEach(fn => fn()); },
    clickSources() { let prevented = false; linkHandlers.click({ preventDefault() { prevented = true; } }); assert(prevented); },
    print() { this.emit('beforeprint'); },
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
  check(lang + ': initial, load and pageshow restoration read every input in the selected currency', () => {
    for (const event of ['initial', 'load', 'pageshow']) {
      for (const currency of ['MXN', 'USD']) {
        const f = fixture(lang);
        if (event !== 'initial') f.run();
        f.segment.value = 'small';
        f.controls.filter(c => c.type === 'radio').forEach(c => { c.checked = c.value === currency; });
        let technical = 0, saved = 0, savedHours = 0;
        const scores = [0.37, 0.60, 0.49, 0.57, 0.37, 0.45, 0.47];
        for (let i = 0; i < 7; i++) {
          const people = i + 0.5, cost = i + 10.25, saving = i === 3 ? 0.14 : 0.07;
          f.elements.get('f-people-' + i).value = String(people);
          f.elements.get('f-cost-' + i).value = String(cost);
          technical += people * 195.3 * scores[i] * cost;
          saved += people * 195.3 * saving * cost;
          savedHours += people * 195.3 * saving;
        }
        if (event === 'initial') f.run(); else f.emit(event);
        assert.equal(f.result('technicalValue'), money(technical, currency));
        assert.equal(f.result('savedValue'), money(saved, currency));
        assert.equal(f.result('annualValue'), money(saved * 12, currency));
        assert.equal(f.result('savedHours'), Math.round(savedHours).toLocaleString(locale) + ' h');
        assert(f.currencyLabels.every(c => c.textContent === currency));
        assert.equal(f.elements.get('mid-definition').hidden, true);
        f.emit('pageshow');
        assert.equal(f.result('annualValue'), money(saved * 12, currency));
        f.currency(currency === 'USD' ? 'MXN' : 'USD');
        f.currency(currency);
        assert.equal(f.result('annualValue'), money(saved * 12, currency));
      }
    }
  });
  check(lang + ': fresh contexts preserve restored USD presets and typed MXN costs', () => {
    for (const scenario of ['USD preset', 'MXN edit', 'MXN edit without input event']) {
      const before = fixture(lang); before.run();
      if (scenario === 'USD preset') {
        before.select('enterprise'); before.currency('USD');
        assert.equal(before.result('annualValue'), money(1274800, 'USD'));
      } else {
        before.set('f-cost-0', '100.49');
      }
      const ids = ['technicalHours', 'technicalValue', 'savedHours', 'savedValue', 'annualValue'];
      const totals = ids.map(id => before.result(id));
      const visible = before.controls.filter(c => c.type === 'number').map(c => c.value);
      const canonical = before.elements.get('f-cost-mxn-0')?.value;
      for (const event of ['initial', 'load', 'pageshow']) {
        const restored = fixture(lang);
        if (event !== 'initial') restored.run();
        restored.restoreControls(before);
        if (scenario === 'MXN edit without input event') {
          // The browser may restore an edit made after the last input handler ran.
          restored.elements.get('f-cost-mxn-0').value = '365';
        }
        if (event === 'initial') restored.run(); else restored.emit(event);
        assert.deepEqual(ids.map(id => restored.result(id)), totals);
        assert.deepEqual(restored.controls.filter(c => c.type === 'number').map(c => c.value), visible);
        assert.equal(restored.elements.get('f-cost-mxn-0').value, canonical);
        restored.emit('load'); restored.emit('pageshow');
        assert.deepEqual(ids.map(id => restored.result(id)), totals);
        assert.deepEqual(restored.controls.filter(c => c.type === 'number').map(c => c.value), visible);
      }
    }
  });
  check(lang + ': sales use the exact fixed segment wording', () => {
    const sales = lang === 'en' ? [
      'about MXN 4 million', 'about MXN 35 million (USD 1.9 million)',
      'USD 25 million (MXN 474 million)', 'USD 200 million (MXN 3,793 million)',
    ] : [
      'unos MXN 4 millones', 'unos MXN 35 millones (USD 1.9 millones)',
      'USD 25 millones (MXN 474 millones)', 'USD 200 millones (MXN 3,793 millones)',
    ];
    const f = fixture(lang); f.run();
    Object.keys(expected).forEach((segment, i) => {
      f.select(segment);
      const sample = f.elements.get('company-sample').textContent;
      assert(sample.includes((lang === 'en' ? 'annual sales ' : 'ventas anuales de ') + sales[i] + '.'));
      f.currency('USD'); assert.equal(f.elements.get('company-sample').textContent, sample);
      f.currency('MXN'); assert.equal(f.elements.get('company-sample').textContent, sample);
    });
  });
  check(lang + ': source clicks, initial hash and hash changes open the fold and focus its summary', () => {
    const hash = lang === 'en' ? '#sources' : '#fuentes';
    const f = fixture(lang); f.win.location.hash = hash; f.run();
    assert(f.sources.open); assert.equal(f.doc.activeElement, f.summary);
    for (let repeat = 0; repeat < 2; repeat++) {
      f.sources.open = false; f.doc.activeElement = null; f.clickSources();
      assert(f.sources.open); assert.equal(f.doc.activeElement, f.summary); assert.equal(f.win.location.hash, hash);
    }
    f.sources.open = false; f.doc.activeElement = null; f.emit('hashchange');
    assert(f.sources.open); assert.equal(f.doc.activeElement, f.summary);
    f.sources.open = false; f.doc.activeElement = null; f.win.location.hash = '#calc'; f.emit('hashchange');
    assert.equal(f.sources.open, false); assert.equal(f.doc.activeElement, null);
  });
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
  check(lang + ': currencies round displayed costs, keep fixed sales and preserve unrounded totals', () => {
    const f = fixture(lang); f.run();
    for (const segment of Object.keys(expected)) {
      f.select(segment);
      const source = JSON.parse(readFileSync(new URL(lang === 'es' ? 'caio.html' : 'en/caio.html', root), 'utf8')
        .match(/data-model="([^"]+)"/)[1].replaceAll('&quot;', '"').replaceAll('&#x27;', "'").replaceAll('&amp;', '&'));
      const c = source.companies[segment];
      const sample = f.elements.get('company-sample').textContent;
      const technical = c.people.reduce((v, n, i) => v + n * 195.3 * source.departments[i][1] * c.costs[i], 0);
      const saved = c.people.reduce((v, n, i) => v + n * 195.3 * source.departments[i][2] * c.costs[i], 0);
      f.currency('USD');
      assert.equal(f.result('technicalValue'), money(technical / 18.9643, 'USD'));
      assert.equal(f.result('savedValue'), money(saved / 18.9643, 'USD'));
      assert.equal(f.result('annualValue'), money(saved * 12 / 18.9643, 'USD'));
      c.costs.forEach((cost, i) => assert.equal(f.elements.get('f-cost-' + i).value, (cost / 18.9643).toFixed(2)));
      assert.equal(f.elements.get('company-sample').textContent, sample);
      assert(f.currencyLabels.every(c => c.textContent === 'USD'));
      // Segment changes must reset in the current currency.
      f.select(segment);
      assert.equal(f.elements.get('f-cost-0').value, (c.costs[0] / 18.9643).toFixed(2));
      for (let i = 0; i < 20; i++) { f.emit('pageshow'); f.currency('MXN'); f.emit('pageshow'); f.currency('USD'); }
      f.currency('MXN');
      c.costs.forEach((cost, i) => assert.equal(f.elements.get('f-cost-' + i).value, String(cost)));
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
    assert.equal(f.elements.get('f-cost-0').value, (365 / 18.9643).toFixed(2));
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
