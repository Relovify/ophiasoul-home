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
  return { contains: name => all.has(name), add: name => all.add(name), toggle: (name, on) => on ? all.add(name) : all.delete(name) };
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

function fixture(lang = 'es', fail = '') {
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
  const win = { scrollY: 0, innerHeight: 900, addEventListener: (event, handler) => { windowHandlers[event] = handler; }, requestAnimationFrame: fn => fn() };
  const doc = {
    documentElement: html,
    getElementById: id => elements.get(id),
    querySelector: selector => selector === '.calc' ? calc : selector === '[data-slide]' ? {
      getBoundingClientRect() { if (fail === 'header') throw Error('controller unavailable'); return { bottom: 900 - win.scrollY }; },
    } : null,
    querySelectorAll: () => [],
  };
  const context = { document: doc, window: win, Intl: fail === 'calculator' ? { NumberFormat() { throw Error('formatter unavailable'); } } : Intl };
  return {
    controls, elements, output, hints, html, win,
    run() { runInNewContext(script, context, { filename: fileURLToPath(new URL('assets/site.js', root)) }); },
    set(id, value) { const target = elements.get(id); target.value = value; handlers.input({ target }); },
    scroll(y) { win.scrollY = y; windowHandlers.scroll(); },
    currency(code) { const target = controls.find(c => c.type === 'radio' && c.value === code); target.checked = true; handlers.change({ target }); },
    result(id) { return elements.get('r-' + id).textContent; },
  };
}

let passed = 0;
function check(name, test) {
  test();
  passed += 1;
  console.log('PASS ' + name);
}

for (const lang of ['es', 'en']) {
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
console.log(`${passed} behavior checks passed. Browser rendering and native validation UI are not tested.`);
