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
    disabled: 'disabled' in attributes, checked: 'checked' in attributes,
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
  const output = { hidden: false }, hints = [{ hidden: true }], handlers = {};
  const calcAttrs = attrs(source.match(/<div class="calc dash"([^>]+)>/)[1]);
  const calc = {
    getAttribute: key => calcAttrs[key] ?? null,
    setAttribute: (key, value) => { calcAttrs[key] = value; },
    style: { setProperty() {} },
    addEventListener: (event, handler) => { handlers[event] = handler; },
    querySelectorAll: selector => selector === 'input' ? controls : selector === '.num' ? controls.filter(c => c.type === 'number') :
      selector === '.slider' ? controls.filter(c => c.type === 'range') : selector === '.calc-edit-hint' ? hints : [],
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
    controls, elements, output, hints, html, win, frames,
    run() { runInNewContext(script, context, { filename: fileURLToPath(new URL('assets/site.js', root)) }); },
    set(id, value) { const target = elements.get(id); target.value = value; handlers.input({ target }); },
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

for (const lang of ['es', 'en']) {
  check(lang + ': calculator initializes and recalculates without :has() support or hero motion', () => {
    const f = fixture(lang); f.run();
    assert(f.controls.every(c => !c.disabled));
    assert.equal(f.result('horas'), '192 h');
    f.set('f-parte', '40');
    assert.equal(f.result('horas'), '384 h');
    assert.equal(f.output.hidden, false);
  });
  check(lang + ': defaults, initialization and currency round trip', () => {
    const f = fixture(lang);
    assert(f.controls.every(c => c.disabled));
    f.run();
    assert(f.controls.every(c => !c.disabled));
    assert.equal(f.hints[0].hidden, false);
    assert.equal(f.result('horas'), '192 h');
    assert.equal(f.result('mes'), lang === 'es' ? '$35,700' : 'MX$35,700');
    f.currency('USD');
    assert.equal(f.elements.get('f-costo').value, '8');
    assert.equal(f.elements.get('f-costoerror').value, '25');
    assert.equal(f.result('mes'), new Intl.NumberFormat(lang === 'es' ? 'es-MX' : 'en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(1800));
    f.currency('MXN');
    assert.equal(f.result('mes'), lang === 'es' ? '$35,700' : 'MX$35,700');
  });
  for (const [id, currency, value, month, year, sliderStep] of [
    ['costo', 'MXN', '161', 35900, 430900, '10'],
    ['costoerror', 'MXN', '525', 36000, 431600, '50'],
    ['costo', 'USD', '10.25', 2200, 26600, '0.5'],
    ['costoerror', 'USD', '25.25', 1800, 21500, '2.5'],
  ]) {
    check(`${lang}: ${currency} ${value} in ${id} keeps exact amounts and visible results`, () => {
      const f = fixture(lang); f.run();
      f.currency(currency);
      f.set('f-' + id, value);
      const number = f.elements.get('f-' + id), slider = f.elements.get('s-' + id);
      const money = new Intl.NumberFormat(lang === 'es' ? 'es-MX' : 'en-US', {
        style: 'currency', currency, maximumFractionDigits: 0,
      });
      assert.equal(number.getAttribute('aria-invalid'), 'false');
      assert.equal(f.elements.get('e-f-' + id).textContent, '');
      assert.equal(f.output.hidden, false);
      assert.equal(number.value, value);
      assert.equal(number.step, 'any');
      assert.equal(slider.step, sliderStep);
      assert.equal(f.result('mes'), money.format(month));
      assert.equal(f.result('anio'), money.format(year));

      f.currency(currency === 'MXN' ? 'USD' : 'MXN');
      assert.equal(number.step, 'any');
      assert.equal(f.output.hidden, false);
      f.currency(currency);
      assert.equal(number.step, 'any');
      assert.equal(slider.step, sliderStep);
      assert.equal(number.value, value);
      assert.equal(f.output.hidden, false);
      assert.equal(f.result('mes'), money.format(month));
      assert.equal(f.result('anio'), money.format(year));
    });
  }
  check(lang + ': money rejects missing and negative amounts and accepts zero in both currencies', () => {
    for (const currency of ['MXN', 'USD']) {
      for (const id of ['costo', 'costoerror']) {
        const f = fixture(lang); f.run();
        f.currency(currency);
        const number = f.elements.get('f-' + id);
        assert.equal(number.min, '0');
        for (const value of ['', '-0.01', 'invalid']) {
          f.set('f-' + id, value);
          assert.equal(number.getAttribute('aria-invalid'), 'true');
          assert(f.elements.get('e-f-' + id).textContent);
          assert.equal(f.output.hidden, true);
        }
        f.set('f-' + id, '0');
        assert.equal(number.getAttribute('aria-invalid'), 'false');
        assert.equal(f.elements.get('e-f-' + id).textContent, '');
        assert.equal(f.output.hidden, false);
      }
    }
  });
  for (const id of ['parte', 'evitados']) {
    check(lang + ': ' + id + ' rejects 150 without clamping and recovers', () => {
      const f = fixture(lang); f.run();
      f.set('f-' + id, '150');
      assert.equal(f.elements.get('s-' + id).max, '100');
      assert.equal(f.elements.get('f-' + id).max, '100');
      assert.equal(f.elements.get('f-' + id).value, '150');
      assert.equal(f.elements.get('f-' + id).getAttribute('aria-invalid'), 'true');
      assert(f.elements.get('e-f-' + id).textContent);
      assert.equal(f.output.hidden, true);
      f.set('f-' + id, '100');
      assert.equal(f.output.hidden, false);
      assert.equal(f.elements.get('e-f-' + id).textContent, '');
      assert.equal(f.elements.get('s-' + id).value, '100');
      f.set('f-' + id, '0');
      assert.equal(f.output.hidden, false);
      assert.equal(f.elements.get('s-' + id).value, '0');
    });
  }
}
check('invalid, empty, negative and fractional values suppress results', () => {
  const f = fixture(); f.run();
  for (const value of ['', '-1', '20.5', 'invalid']) {
    f.set('f-parte', value);
    assert.equal(f.output.hidden, true);
    assert.equal(f.elements.get('f-parte').getAttribute('aria-invalid'), 'true');
  }
  f.set('f-parte', '20');
  assert.equal(f.output.hidden, false);
});
check('unbounded counts grow the slider; zero remains zero', () => {
  const f = fixture(); f.run();
  f.set('f-personas', '1000');
  assert.equal(f.elements.get('s-personas').max, '1000');
  assert.equal(f.result('horas'), '6,400 h');
  f.set('f-personas', '0');
  assert.equal(f.elements.get('s-personas').min, '0');
  assert.equal(f.elements.get('s-personas').value, '0');
  assert.equal(f.result('horas'), '0 h');
  assert.equal(f.result('mes'), '$5,000');
});
check('slider updates repair a percentage error', () => {
  const f = fixture(); f.run();
  f.set('f-parte', '150');
  f.set('s-parte', '40');
  assert.equal(f.output.hidden, false);
  assert.equal(f.elements.get('f-parte').value, '40');
  assert.equal(f.result('horas'), '384 h');
});
check('calculator failure leaves controls disabled', () => {
  const f = fixture('es', 'calculator');
  assert.throws(() => f.run());
  assert(f.controls.every(c => c.disabled));
  assert.equal(f.hints[0].hidden, true);
});
check('header is opt-in after successful initialization and follows scrolling', () => {
  const f = fixture();
  assert.equal(f.html.classList.contains('header-ready'), false);
  f.run();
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
for (const lang of ['es', 'en']) {
  check(lang + ': count exposes the final result before its first frame and finishes at 600 ms', () => {
    const f = fixture(lang, '', false); f.run();
    assert.equal(f.frames.size, 0, 'initial values do not animate');
    f.set('f-parte', '40');
    assert.equal(f.elements.get('final-r-horas').textContent, '384 h');
    assert.equal(f.elements.get('r-horas')['aria-hidden'], 'true');
    assert.equal(f.elements.get('final-r-horas')['aria-live'], 'polite');
    assert.equal(f.result('horas'), '192 h');
    f.frame(0); f.frame(300);
    assert.equal(f.result('horas'), '360 h');
    f.frame(600);
    assert.equal(f.result('horas'), '384 h');
    assert.equal(f.frames.size, 0);
  });
  check(lang + ': rapid changes continue from the current displayed value and cancel old frames', () => {
    const f = fixture(lang, '', false); f.run();
    f.set('f-parte', '40'); f.frame(0); f.frame(300);
    f.set('f-parte', '10');
    assert.equal(f.result('horas'), '360 h');
    assert.equal(f.elements.get('final-r-horas').textContent, '96 h');
    f.frame(301); f.frame(601);
    assert.equal(f.result('horas'), '129 h');
    f.frame(901);
    assert.equal(f.result('horas'), '96 h');
    assert.equal(f.frames.size, 0);
  });
  check(lang + ': currency changes retain final localized values through an interrupted count', () => {
    const f = fixture(lang, '', false); f.run();
    f.currency('USD'); f.frame(0); f.frame(300);
    assert.equal(f.elements.get('final-r-mes').textContent,
      new Intl.NumberFormat(lang === 'es' ? 'es-MX' : 'en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(1800));
    f.currency('MXN'); f.frame(301); f.frame(901);
    assert.equal(f.result('mes'), lang === 'es' ? '$35,700' : 'MX$35,700');
    assert.equal(f.frames.size, 0);
  });
}
check('reduced motion on load and during a count shows the final values immediately', () => {
  const still = fixture('es', '', true); still.run(); still.set('f-parte', '40');
  assert.equal(still.result('horas'), '384 h');
  assert.equal(still.frames.size, 0);
  const moving = fixture('es', '', false); moving.run(); moving.set('f-parte', '40');
  moving.frame(0); moving.frame(100); moving.reduce(true);
  assert.equal(moving.result('horas'), '384 h');
  assert.equal(moving.frames.size, 0);
  moving.reduce(false); moving.set('f-parte', '20');
  assert(moving.frames.size > 0);
  moving.print();
  assert.equal(moving.result('horas'), '192 h');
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
