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
      return { badInput: this.badInput, valid: !this.badInput && this.value !== '' && Number.isFinite(n) &&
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

function fixture(lang = 'es', fail = '', reduced = null, observer = false) {
  const source = readFileSync(new URL(lang === 'es' ? 'caio.html' : 'en/caio.html', root), 'utf8');
  const elements = new Map(), controls = [];
  for (const match of source.matchAll(/<([\w-]+)\b([^>]*)>/g)) {
    const a = attrs(match[2]);
    if (!a.id && !['input', 'button'].includes(match[1])) continue;
    const node = input(a);
    node.textContent = '';
    Object.defineProperty(node, 'innerHTML', {
      get() { return this._html || ''; },
      set(value) { this._html = value; this.textContent = value.replace(/<[^>]*>/g, ''); },
    });
    node.hidden = 'hidden' in a;
    node.style = { setProperty(key, value) { this[key] = value; } };
    node.events = {};
    node.children = [];
    node.appendChild = child => { node.children = node.children.filter(item => item !== child); node.children.push(child); return child; };
    node.closest = selector => selector === 'button' && match[1] === 'button' ? node : null;
    node.addEventListener = (event, handler) => { node.events[event] = handler; };
    node.getBoundingClientRect = () => ({ top: a.id === 'calc-summary' ? 804 : 0, bottom: 160, left: 0, width: 240, height: 160 });
    node.focus = () => { doc.activeElement = node; };
    if (node.classList.contains('slider')) {
      node.parentElement = {
        events: {}, options: {},
        addEventListener(event, handler, options) { this.events[event] = handler; this.options[event] = options; },
      };
      node.sent = [];
      node.dispatchEvent = event => { node.sent.push(event.type); handlers[event.type]?.({ target: node }); };
    }
    if (a.id) elements.set(a.id, node);
    if (['input', 'button'].includes(match[1])) controls.push(node);
  }
  const radios = controls.filter(c => c.name === 'company-segment');
  const sourcesId = lang === 'en' ? 'sources' : 'fuentes';
  const notes = { open: false };
  const summary = { focus() { assert(notes.open && sources.open); doc.activeElement = summary; } };
  const sources = {
    open: false, scrolls: 0,
    closest: selector => selector === 'details.calculator-notes-fold' ? notes : null,
    querySelector: selector => selector === 'summary' ? summary : null,
    scrollIntoView() { assert(notes.open && sources.open); this.scrolls++; },
  };
  const linkHandlers = {};
  const sourcesLink = { addEventListener: (event, handler) => { linkHandlers[event] = handler; } };
  elements.set(sourcesId, sources);
  const handlers = {};
  const calcAttrs = attrs(source.match(/<div class="calc dash sample-calc"([^>]+)>/)[1]);
  const calc = {
    classList: classes(''),
    contains: node => controls.includes(node),
    getAttribute: key => calcAttrs[key]?.replaceAll('&quot;', '"').replaceAll('&#x27;', "'").replaceAll('&amp;', '&') ?? null,
    addEventListener: (event, handler) => { handlers[event] = handler; },
    querySelectorAll: selector => selector === 'input, button' ? controls : selector === 'input[name="company-segment"]' ? radios : selector === '.slider' ? controls.filter(c => c.classList.contains('slider')) : [],
    querySelector: selector => {
      const match = selector.match(/button\[data-index="(\d+)"\]\[data-delta="([^"]+)"\]/);
      return match ? controls.find(c => c.getAttribute('data-index') === match[1] && c.getAttribute('data-delta') === match[2]) : null;
    },
  };
  const html = { lang, classList: classes('') }, windowHandlers = {};
  const frames = new Map();
  let frameId = 0, preferenceChanged;
  const preference = { matches: reduced, addEventListener: (event, handler) => { preferenceChanged = handler; } };
  const win = { location: { hash: '' }, scrollY: 0, innerHeight: 900, addEventListener: (event, handler) => { (windowHandlers[event] ??= []).push(handler); }, requestAnimationFrame: fn => fn() };
  win.scrollBy = (x, y) => { win.lastFocusScroll = y; };
  let summaryCallback;
  const summaryTargets = new Set(), timers = new Map();
  let timerId = 0;
  win.setTimeout = (fn, delay) => { assert.equal(delay, 500); timers.set(++timerId, fn); return timerId; };
  win.clearTimeout = id => timers.delete(id);
  win.matchMedia = query => ({ matches: query.includes('max-width') ? true : reduced === null ? true : reduced, addEventListener() {} });
  if (observer) win.IntersectionObserver = class {
    constructor(callback) { if (observer === 'broken') throw Error('observer unavailable'); summaryCallback = callback; }
    observe(target) { summaryTargets.add(target); }
  };
  if (reduced !== null) {
    win.matchMedia = query => query.includes('max-width') ? { matches: true } : preference;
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
      if (selector === 'details.fold:not([open])') return [notes, sources].filter(fold => !fold.open);
      return [];
    },
  };
  const context = { document: doc, window: win, Event: class { constructor(type, options) { this.type = type; Object.assign(this, options); } }, Intl: fail === 'calculator' ? { NumberFormat() { throw Error('formatter unavailable'); } } : Intl };
  return {
    controls, radios, elements, html, win, frames, notes, sources, summary, doc,
    model: JSON.parse(calc.getAttribute('data-model')),
    run() { runInNewContext(script, context, { filename: fileURLToPath(new URL('assets/site.js', root)) }); },
    set(id, value) { const target = elements.get(id); target.value = value; handlers.input({ target }); },
    select(value) { const target = radios.find(r => r.value === value); radios.forEach(r => { r.checked = r === target; }); handlers.change({ target }); },
    horizon(value) {
      const target = elements.get('path-horizon-' + value);
      for (const month of [18, 24]) elements.get('path-horizon-' + month).checked = month === value;
      handlers.change({ target });
    },
    chartEvent(event, details = {}) { elements.get('path-chart').events[event]?.(details); },
    include(i, checked) { const target = elements.get('include-' + i); target.checked = checked; handlers.change({ target }); },
    step(i, delta) { const target = calc.querySelector('button[data-index="' + i + '"][data-delta="' + delta + '"]'); handlers.click({ target }); },
    key(id, key) { let prevented = false; handlers.keydown({ target: elements.get(id), key, preventDefault() { prevented = true; } }); return prevented; },
    scroll(y) { win.scrollY = y; this.emit('scroll'); },
    result(id) { return elements.get('r-' + id).textContent; },
    reduce(on) { preference.matches = on; preferenceChanged(); },
    emit(event, details = {}) { (windowHandlers[event] || []).forEach(fn => fn(details)); },
    clickSources() { let prevented = false; linkHandlers.click({ preventDefault() { prevented = true; } }); assert(prevented); },
    intersect(isIntersecting, results = false) {
      const target = results ? elements.get('calculator-results') : calc;
      assert(summaryTargets.has(target)); summaryCallback([{ target, isIntersecting }]);
    },
    flushStatus() { for (const fn of timers.values()) fn(); timers.clear(); },
    timers,
  };
}

let passed = 0;
function check(name, test) {
  test();
  passed += 1;
  console.log('PASS ' + name);
}

const expected = {
  es: { micro: [473, 57053, 75, 9624, 115493], small: [939, 168656, 150, 28675, 344099],
    mid: [7378, 1243317, 1203, 204135, 2449624], enterprise: [60500, 12266145, 9843, 2014641, 24175687] },
  en: { micro: [379, 15090, 60, 2429, 29151], small: [887, 35313, 142, 5718, 68620],
    mid: [4160, 193680, 679, 31925, 383098], enterprise: [134668, 7820496, 21910, 1286024, 15432287] },
};
const keys = ['technicalHours', 'technicalValue', 'savedHours', 'savedValue', 'annualValue'];
const roundedSamples = {
  es: { micro: ['75 h', 'MXN 9.6 mil'], small: ['150 h', 'MXN 29 mil'], mid: ['1,200 h', 'MXN 200 mil'], enterprise: ['9,800 h', 'MXN 2 millones'] },
  en: { micro: ['60 h', 'USD 2.4K'], small: ['140 h', 'USD 5.7K'], mid: ['680 h', 'USD 32K'], enterprise: ['22,000 h', 'USD 1.3M'] },
};
const compact = (value, currency, monetary = true) => {
  const exact = Math.round(Number(value.toFixed(2)));
  const rounded = Number(exact.toPrecision(2));
  if (!monetary) return rounded.toLocaleString('en-US') + ' h';
  const scale = rounded >= 1e6 ? 1e6 : rounded >= 1e3 ? 1e3 : 1;
  const amount = rounded / scale;
  const suffix = currency === 'USD' ? (scale === 1e6 ? 'M' : scale === 1e3 ? 'K' : '') :
    (scale === 1e6 ? (amount === 1 ? ' millón' : ' millones') : scale === 1e3 ? ' mil' : '');
  return currency + ' ' + amount + suffix;
};
for (const lang of ['es', 'en']) {
  const locale = lang === 'es' ? 'es-MX' : 'en-US', currency = lang === 'en' ? 'USD' : 'MXN';
  const money = value => new Intl.NumberFormat(locale, { style: 'currency', currency, currencyDisplay: 'narrowSymbol', maximumFractionDigits: 0 }).format(value);
  const hours = value => new Intl.NumberFormat(locale, { maximumFractionDigits: 0 }).format(value) + ' h';
  const assertTotals = (f, segment) => {
    keys.forEach((key, i) => {
      assert.equal(Number(f.elements.get('r-' + key).getAttribute('data-exact')), expected[lang][segment][i], segment + ': ' + key);
      assert.equal(f.result(key), compact(expected[lang][segment][i], currency, !key.endsWith('Hours')), segment + ': ' + key);
    });
    assert.equal(f.result('savedHours'), roundedSamples[lang][segment][0]);
    assert.equal(f.result('savedValue'), roundedSamples[lang][segment][1]);
  };
  check(lang + ': touch intent preserves vertical gestures and uses horizontal, tap, bounds and currency steps', () => {
    const f = fixture(lang);
    f.run();
    const people = f.elements.get('f-people-0'), cost = f.elements.get('f-cost-0');
    const point = (x, y) => ({ identifier: 1, clientX: x, clientY: y });
    const touch = (slider, type, x, y) => {
      let prevented = false;
      slider.parentElement.events[type]({
        type, touches: type === 'touchend' || type === 'touchcancel' ? [] : [point(x, y)],
        changedTouches: [point(x, y)], target: { closest() { return null; } },
        preventDefault() { prevented = true; },
      });
      return prevented;
    };
    const start = Number(people.value);
    assert.equal(people.parentElement.options.touchmove.passive, false);
    assert.equal(touch(people, 'touchstart', 60, 50), false);
    assert.equal(touch(people, 'touchmove', 62, 56), false, 'under threshold stays undecided');
    assert.equal(touch(people, 'touchmove', 62, 70), false);
    assert.equal(touch(people, 'touchmove', 200, 80), false, 'vertical intent stays locked');
    touch(people, 'touchend', 200, 80);
    assert.equal(Number(people.value), start);
    assert.deepEqual(people.sent, []);
    touch(people, 'touchstart', 60, 50);
    assert.equal(touch(people, 'touchmove', 110, 52), true);
    assert.notEqual(Number(people.value), start);
    assert.equal(Number(people.value) % .5, 0);
    assert.deepEqual(people.sent, ['input']);
    assert.equal(touch(people, 'touchmove', 240, 180), true, 'horizontal intent stays locked');
    touch(people, 'touchend', 240, 180);
    assert.equal(Number(people.value), Number(people.max));
    assert.deepEqual(people.sent, ['input', 'input', 'change']);
    touch(people, 'touchstart', 13, 50);
    touch(people, 'touchend', 13, 50);
    assert.equal(Number(people.value), Number(people.min), 'track tap reaches the minimum');
    touch(cost, 'touchstart', 100, 50);
    touch(cost, 'touchmove', 150, 52);
    touch(cost, 'touchend', 150, 52);
    const step = lang === 'es' ? 5 : .5;
    assert.equal(Number(cost.value) % step, 0);
    assert.equal(Number(cost.getAttribute('data-cost')), Number(cost.value));
    assert.deepEqual(cost.sent, ['input', 'change']);
    f.include(0, false);
    const disabledValue = people.value, count = people.sent.length;
    touch(people, 'touchstart', 100, 50);
    touch(people, 'touchmove', 200, 50);
    touch(people, 'touchend', 200, 50);
    assert.equal(people.value, disabledValue);
    assert.equal(people.sent.length, count);
    const desktop = fixture(lang);
    const matchMedia = desktop.win.matchMedia;
    desktop.win.matchMedia = query => query === '(pointer: coarse)' ? { matches: false } : matchMedia(query);
    desktop.run();
    const mouseRange = desktop.elements.get('f-people-0'), mouseValue = mouseRange.value;
    touch(mouseRange, 'touchstart', 100, 50);
    touch(mouseRange, 'touchmove', 200, 50);
    touch(mouseRange, 'touchend', 200, 50);
    assert.equal(mouseRange.value, mouseValue, 'fine pointer keeps native range handling');
    assert.deepEqual(mouseRange.sent, []);
  });
  check(lang + ': all four samples retain exact defaults and page currency through repeated restores', () => {
    const f = fixture(lang);
    assert.equal(f.controls.length, 73);
    const modelControls = f.controls.filter(c => !/^(?:estimate-|choose-|toggle-)/.test(c.id || ''));
    assert.equal(modelControls.length, 55);
    assert(modelControls.every(c => c.disabled && c.getAttribute('autocomplete') === 'off'));
    for (const [id, completion] of Object.entries({ email: 'email', first_name: 'given-name', last_name: 'family-name', company_name: 'organization' })) {
      assert.equal(f.elements.get('estimate-' + id).getAttribute('autocomplete'), completion);
    }
    assert.equal(f.radios.filter(r => r.checked)[0].value, 'mid');
    f.run();
    for (const segment of Object.keys(expected[lang])) {
      f.select(segment);
      assertTotals(f, segment);
      const selected = f.model.segments.find(size => size.key === segment);
      assert.equal(f.elements.get('selected-company-name').textContent, selected.label);
      for (const token of selected.tokens) {
        assert.equal(f.elements.get('selected-company-' + token.icon).textContent, token.text);
      }
      const company = f.model.companies[segment];
      f.model.departments.forEach((d, i) => {
        const people = f.elements.get('f-people-' + i), cost = f.elements.get('f-cost-' + i);
        assert.equal(Number(people.max), 3 * Math.max(...company.people));
        assert.equal(Number(cost.value), company.costPerHour[i]);
        assert.equal(Number(cost.getAttribute('data-cost')), company.costPerHour[i]);
        assert.equal(cost.step, 'any', 'default can sit between currency steps');
        assert(!people.disabled && !cost.disabled);
        assert.equal(f.elements.get('include-' + i).getAttribute('aria-checked'), 'true');
        assert(people.getAttribute('aria-valuetext').includes(f.model.peopleUnit));
        assert(cost.getAttribute('aria-valuetext').includes(currency + ' ' + f.model.costUnit));
      });
      for (let i = 0; i < 20; i++) f.emit('pageshow', { persisted: true });
      assertTotals(f, segment);
      assert(!f.elements.has('mid-definition'), 'definitions remain in the four-segment notes list');
      assert.equal(f.elements.get('micro-limit').hidden, segment !== 'micro');
      assert.equal(f.elements.get('sample-staff').textContent, new Intl.NumberFormat(locale).format(company.staff));
      assert.equal(f.elements.get('sample-sales').textContent, company.salesText);
      assert.equal(f.elements.get('sample-frontline').textContent,
        new Intl.NumberFormat(locale).format(company.frontline) + (lang === 'en' ? ' front line, excluded from the calculation' : ' de primera línea, fuera del cálculo'));
      assert.equal(f.elements.get('company-sample').textContent, f.model.sampleLine.replace('{staff}', new Intl.NumberFormat(locale).format(company.staff))
        .replace('{sales}', company.salesText).replace('{frontline}', new Intl.NumberFormat(locale).format(company.frontline)));
    }
  });
  check(lang + ': sales use only the page currency', () => {
    const sales = lang === 'en' ? ['about $1.9 million', 'about $6.4 million', '$50 million', '$2 billion']
      : ['unos $4 millones', 'unos $35 millones', '$474 millones', '$3,793 millones'];
    const f = fixture(lang); f.run();
    Object.keys(expected[lang]).forEach((segment, i) => {
      f.select(segment);
      assert(f.elements.get('company-sample').textContent.includes(sales[i]));
    });
  });
  check(lang + ': possible path follows samples, horizons, pointer, keyboard and zero totals', () => {
    const f = fixture(lang); f.run();
    assert(!f.elements.get('path-horizon').hidden);
    const interpolate = (m, h, s, c) => m <= 12 ? s * (1 - (1 - m / 12) ** 2)
      : s + (c - s) * (3 * ((m - 12) / (h - 12)) ** 2 - 2 * ((m - 12) / (h - 12)) ** 3);
    const totals = () => {
      let savedHours = 0, technicalHours = 0, savedValue = 0, technicalValue = 0;
      f.model.departments.forEach((d, i) => {
        const team = f.elements.get('include-' + i).checked ? Number(f.elements.get('f-people-' + i).value) * f.model.hoursPerMonth : 0;
        const cost = Number(f.elements.get('f-cost-' + i).getAttribute('data-cost'));
        savedHours += team * d.firstYearRate;
        technicalHours += team * d.automationScore;
        savedValue += team * d.firstYearRate * cost;
        technicalValue += team * d.automationScore * cost;
      });
      return { savedHours, technicalHours, savedValue, technicalValue };
    };
    const assertReadout = (month, horizon) => {
      const t = totals();
      const text = f.model.pathReadout.replace('{hours} h', '{hours}').replace('{value} ' + currency, '{value}').replace('{month}', month)
        .replace('{hours}', compact(interpolate(month, horizon, t.savedHours, t.technicalHours), currency, false))
        .replace('{value}', compact(interpolate(month, horizon, t.savedValue, t.technicalValue), currency));
      assert.equal(f.elements.get('path-readout').textContent, text);
      assert.equal(parseFloat(f.elements.get('path-marker').style.left).toFixed(6), ((10 + 220 * month / horizon) / 240 * 100).toFixed(6));
      const y = 140 - 120 * interpolate(month, horizon, t.savedHours, t.technicalHours) / Math.max(t.technicalHours, 1);
      assert.equal(parseFloat(f.elements.get('path-marker').style.top).toFixed(6), (y / 160 * 100).toFixed(6));
    };
    assertReadout(12, 24);
    f.horizon(18); assertReadout(12, 18);
    f.horizon(24); assertReadout(12, 24);
    for (const segment of Object.keys(expected[lang])) {
      f.select(segment);
      for (const horizon of [18, 24]) {
        f.horizon(horizon);
        assertReadout(12, horizon);
        const t = totals(), body = f.elements.get('path-table-body').innerHTML;
        const rows = [...body.matchAll(/<tr data-month="(\d+)"><th scope="row">\d+<\/th><td>(.*?)<\/td><td>(.*?)<\/td><\/tr>/g)];
        assert.deepEqual(rows.map(r => Number(r[1])), horizon === 24 ? [0, 6, 12, 18, 24] : [0, 6, 12, 18]);
        for (const [, m, h, v] of rows) {
          assert.equal(h, hours(Math.round(Number(interpolate(Number(m), horizon, t.savedHours, t.technicalHours).toFixed(2)))).replace(' h', ''));
          assert.equal(v, money(Math.round(Number(interpolate(Number(m), horizon, t.savedValue, t.technicalValue).toFixed(2)))));
        }
        const milestones = [...f.elements.get('path-milestones').innerHTML.matchAll(/<div class="path-milestone" data-month="(\d+)">(.*?)<\/div>/g)];
        assert.deepEqual(milestones.map(m => Number(m[1])), horizon === 24 ? [6, 12, 18, 24] : [6, 12, 18]);
        const markers = f.elements.get('path-milestone-markers').innerHTML;
        for (const [, month, content] of milestones) {
          const h = interpolate(Number(month), horizon, t.savedHours, t.technicalHours);
          const v = interpolate(Number(month), horizon, t.savedValue, t.technicalValue);
          const values = [...content.matchAll(/data-exact="(\d+)"[^>]*>([^<]+)<\/span>/g)];
          const exactHours = Math.round(Number(h.toFixed(2))), exactValue = Math.round(Number(v.toFixed(2)));
          assert.deepEqual(values.map(m => Number(m[1])), [exactHours, exactValue]);
          assert.deepEqual(values.map(m => m[2]), [compact(h, currency, false), compact(v, currency)]);
          assert(markers.includes('data-month="' + month + '"'));
          assert(f.elements.get('path-description').textContent.includes(hours(exactHours) + '; ' + new Intl.NumberFormat(locale, { maximumFractionDigits: 0 }).format(exactValue) + ' ' + currency));
        }
        const desc = f.elements.get('path-description').textContent;
        for (const key of ['savedHours', 'technicalHours']) assert(desc.includes(hours(t[key]).replace(' h', '')));
        for (const key of ['savedValue', 'technicalValue']) assert(desc.includes(money(t[key])));
        assert(desc.includes(String(horizon)));
        for (let month = 0; month <= horizon; month++) {
          f.chartEvent('pointermove', { clientX: 10 + 220 * month / horizon });
          assertReadout(month, horizon);
        }
        f.chartEvent('pointerdown', { clientX: 10 + 220 * 6.2 / horizon }); assertReadout(6, horizon);
        f.chartEvent('pointerleave'); assertReadout(6, horizon);
        f.chartEvent('pointerdown', { clientX: 10 + 220 * 6 / horizon, pointerType: 'touch' });
        f.chartEvent('pointerleave', { pointerType: 'touch' }); assertReadout(6, horizon);
        f.chartEvent('pointerleave', { pointerType: 'mouse' }); assertReadout(6, horizon);
        f.chartEvent('pointerdown', { clientX: 230 }); assertReadout(horizon, horizon);
        assert(f.key('path-chart', 'ArrowLeft')); assertReadout(horizon - 1, horizon);
        assert(f.key('path-chart', 'ArrowRight')); assertReadout(horizon, horizon);
        f.key('path-chart', 'ArrowRight'); assertReadout(horizon, horizon);
        f.chartEvent('pointermove', { clientX: -100 }); assertReadout(0, horizon);
        f.key('path-chart', 'ArrowLeft'); assertReadout(0, horizon);
        f.chartEvent('pointerdown', { clientX: 10 + 220 * 12 / horizon }); assertReadout(12, horizon);
      }
    }
    f.chartEvent('pointerdown', { clientX: 10 + 220 * 20 / 24 }); assertReadout(20, 24);
    f.horizon(18); assertReadout(18, 18);
    f.horizon(24); assertReadout(18, 24);
    f.key('path-chart', 'ArrowLeft'); assertReadout(17, 24);
    f.horizon(18); assertReadout(17, 18);
    f.horizon(24); assertReadout(17, 24);
    for (const update of [() => f.set('f-people-0', '2.5'), () => f.set('f-cost-0', '100'), () => f.include(0, false)]) {
      const old = f.elements.get('path-curve').getAttribute('d') + f.elements.get('path-description').textContent;
      update(); assertReadout(17, 24);
      assert.notEqual(f.elements.get('path-curve').getAttribute('d') + f.elements.get('path-description').textContent, old);
    }
    for (let i = 0; i < 7; i++) f.include(i, false);
    assertReadout(17, 24);
    assert(f.elements.get('calculator-path').hidden);
    assert(!f.elements.get('calculator-empty').hidden);
    assert(f.elements.get('path-plot').classList.contains('path-labels-close'));
    assert(!f.elements.get('path-curve').getAttribute('d').includes('NaN'));
    f.select('mid');
    f.elements.get('path-plot').getBoundingClientRect = () => ({ width: 24, height: 16 });
    f.emit('resize'); assert(f.elements.get('path-plot').classList.contains('path-labels-close'));
    f.elements.get('path-plot').getBoundingClientRect = () => ({ width: 240, height: 160 });
    f.emit('resize'); assert(!f.elements.get('path-plot').classList.contains('path-labels-close'));
    f.elements.get('path-horizon-18').checked = true;
    f.elements.get('path-horizon-24').checked = false;
    f.emit('pageshow', { persisted: true }); assertReadout(17, 18);
  });
  check(lang + ': summary follows edits and observers; hidden figures use whole localized units', () => {
    const f = fixture(lang, '', null, true); f.run();
    const bar = f.elements.get('calc-summary');
    assert(bar.hidden); f.intersect(true); assert(!bar.hidden);
    const focused = f.elements.get('value-f-people-0');
    focused.getBoundingClientRect = () => ({ bottom: 880 });
    focused.focus(); f.intersect(true);
    assert.equal(f.win.lastFocusScroll, 88);
    f.doc.activeElement = null;
    f.intersect(true, true); assert(bar.hidden);
    f.intersect(false, true); assert(!bar.hidden);
    for (const update of [() => {}, () => f.set('f-people-0', '2.5'), () => f.include(3, false), () => f.select('small')]) {
      update();
      assert.equal(f.elements.get('summary-money').textContent, f.result('savedValue'));
      assert.equal(f.elements.get('summary-hours').textContent, f.result('savedHours'));
      keys.forEach(key => {
        const exact = Number(f.elements.get('r-' + key).getAttribute('data-exact'));
        assert.equal(f.elements.get('exact-total-' + key).textContent, key.endsWith('Hours') ? hours(exact) : money(exact) + ' ' + currency);
      });
      assert.equal(Number(f.elements.get('value-f-cost-0').value),
        Math.round(Number(f.elements.get('f-cost-0').getAttribute('data-cost'))));
    }
    f.intersect(false); assert(bar.hidden);
    for (const available of [false, 'broken']) {
      const fallback = fixture(lang, '', null, available); fallback.run();
      assert(fallback.elements.get('calc-summary').hidden);
    }
  });
  check(lang + ': switches exclude departments, disable levers and preserve their values', () => {
    const f = fixture(lang); f.run();
    const before = f.result('savedValue'), company = f.model.companies.mid;
    f.include(0, false);
    assert.equal(f.elements.get('include-0').getAttribute('aria-checked'), 'false');
    assert(f.elements.get('f-people-0').disabled && f.elements.get('f-cost-0').disabled);
    assert(f.elements.get('department-0').classList.contains('is-excluded'));
    assert(f.elements.get('share-0').hidden);
    assert.equal(f.elements.get('row-money-0').textContent, money(0));
    const saved = company.people.reduce((sum, n, i) => sum + (i ? n * f.model.hoursPerMonth * f.model.departments[i].firstYearRate * company.costPerHour[i] : 0), 0);
    assert.equal(f.result('savedValue'), compact(saved, currency));
    f.include(0, true); assert.equal(f.result('savedValue'), before);
    for (let i = 0; i < 7; i++) f.include(i, false);
    assert.equal(f.result('savedValue'), compact(0, currency));
    assert.equal(f.result('technicalHours'), compact(0, currency, false));
    assert.equal(f.elements.get('technical-meter').value, 0);
    for (let i = 0; i < 7; i++) assert.equal(f.elements.get('share-bar-' + i).style.width, '0%');
    f.select('micro');
    assert(!f.elements.get('f-people-5').disabled);
    assert.equal(Number(f.elements.get('f-people-5').value), 0);
    f.step(5, 0.5);
    assert.equal(Number(f.elements.get('f-people-5').value), 0.5);
    assert.notEqual(f.elements.get('row-money-5').textContent, money(0));
  });
  check(lang + ': picker arrows, people buttons, cost keys and steps work without animation', () => {
    const f = fixture(lang, '', false); f.run();
    assert(f.key('segment-mid', 'ArrowRight'));
    assert.equal(f.doc.activeElement.id, 'segment-enterprise');
    assertTotals(f, 'enterprise');
    f.key('segment-enterprise', 'Home'); assertTotals(f, 'micro');
    f.step(5, -0.5); assert.equal(Number(f.elements.get('f-people-5').value), 0);
    for (let i = 0; i < 10; i++) f.step(5, 0.5);
    assert.equal(Number(f.elements.get('f-people-5').value), 5);
    f.select('mid');
    f.set('f-people-0', '15.5');
    assert.equal(f.elements.get('value-f-people-0').value, '15.5');
    const cost = f.elements.get('f-cost-0'), step = lang === 'en' ? 0.5 : 5;
    f.key(cost.id, 'ArrowRight');
    assert.equal(cost.step, 'any');
    assert(Math.abs(Number(cost.value) / step - Math.round(Number(cost.value) / step)) < 1e-9);
    const moved = Number(cost.value);
    f.key(cost.id, 'ArrowLeft'); assert.equal(Number(cost.value), moved - step);
    f.key(cost.id, 'Home'); assert.equal(Number(cost.value), Number(cost.min));
    f.key(cost.id, 'End'); assert.equal(Number(cost.value), Number(cost.max));
    f.set(cost.id, lang === 'en' ? '40.26' : '101');
    assert.equal(Number(cost.value), lang === 'en' ? 40.5 : 100);
    assert.equal(f.frames.size, 0, 'calculator does not animate');
  });
  check(lang + ': typed bounds and steps reject drafts and keep exact untouched costs; status waits for edits to stop', () => {
    const f = fixture(lang); f.run();
    const before = keys.map(key => f.result(key));
    for (const id of ['value-f-people-0', 'value-f-cost-0']) {
      const field = f.elements.get(id);
      for (const value of ['', '-', '1e', String(Number(field.max) + 1), String(Number(field.min) - 1), '1.23']) {
        f.set(id, value);
        assert.deepEqual(keys.map(key => f.result(key)), before, id + ': ' + value);
      }
    }
    f.set('value-f-people-0', '2.5');
    assert.equal(f.elements.get('f-people-0').value, '2.5');
    assert.notDeepEqual(keys.map(key => f.result(key)), before);
    f.set('value-f-cost-0', '100');
    assert.equal(Number(f.elements.get('f-cost-0').getAttribute('data-cost')), 100);
    assert.equal(f.timers.size, 1);
    assert.equal(f.elements.get('calculator-status').textContent, '');
    f.flushStatus();
    assert(f.elements.get('calculator-status').textContent.includes(money(Number(f.elements.get('r-savedValue').getAttribute('data-exact')))));
    assert(f.elements.get('calculator-status').textContent.includes(money(Number(f.elements.get('r-annualValue').getAttribute('data-exact')))));
    for (const segment of Object.keys(expected[lang])) {
      f.select(segment);
      for (const name of ['people', 'cost']) {
        const ranges = f.model.departments.map((_, i) => f.elements.get('f-' + name + '-' + i));
        assert.equal(new Set(ranges.map(r => Number(r.min))).size, 1);
        assert.equal(new Set(ranges.map(r => Number(r.max))).size, 1);
      }
    }
  });
  check(lang + ': persisted pageshow reads radio, switch and slider controls before recalculating', () => {
    const f = fixture(lang); f.run();
    // Change DOM controls without dispatching input/change. Script state still contains mid-market.
    f.radios.forEach(r => { r.checked = r.value === 'small'; });
    const company = f.model.companies.small;
    company.people.forEach((n, i) => {
      f.elements.get('f-people-' + i).value = String(n);
      f.elements.get('f-cost-' + i).value = String(company.costPerHour[i]);
    });
    f.elements.get('f-people-0').value = '2.5';
    f.elements.get('f-cost-0').value = lang === 'en' ? '40' : '600';
    f.elements.get('include-3').checked = false;
    f.emit('pageshow', { persisted: false }); assertTotals(f, 'mid');
    f.emit('pageshow', { persisted: true });
    let savedHours = 0, savedValue = 0, technicalHours = 0, technicalValue = 0, team = 0;
    company.people.forEach((n, i) => {
      const people = i === 3 ? 0 : i === 0 ? 2.5 : n;
      const hourly = i === 0 ? (lang === 'en' ? 40 : 600) : company.costPerHour[i];
      team += people * f.model.hoursPerMonth;
      savedHours += people * f.model.hoursPerMonth * f.model.departments[i].firstYearRate;
      savedValue += people * f.model.hoursPerMonth * f.model.departments[i].firstYearRate * hourly;
      technicalHours += people * f.model.hoursPerMonth * f.model.departments[i].automationScore;
      technicalValue += people * f.model.hoursPerMonth * f.model.departments[i].automationScore * hourly;
    });
    assert.equal(f.result('savedHours'), compact(savedHours, currency, false));
    assert.equal(f.result('savedValue'), compact(savedValue, currency));
    assert.equal(f.result('annualValue'), compact(savedValue * 12, currency));
    assert.equal(f.result('technicalHours'), compact(technicalHours, currency, false));
    assert.equal(f.result('technicalValue'), compact(technicalValue, currency));
    assert.equal(f.elements.get('technical-meter').max, team);
    assert.equal(f.elements.get('include-3').getAttribute('aria-checked'), 'false');
    assert(f.elements.get('share-3').hidden && f.elements.get('f-people-3').disabled);
    assert(f.elements.get('company-sample').textContent.includes(f.model.companies.small.salesText));
    assert.equal(Number(f.elements.get('f-people-0').max), Math.max(...company.people) * 3);
    const values = keys.map(key => f.result(key));
    f.emit('pageshow', { persisted: true });
    assert.deepEqual(keys.map(key => f.result(key)), values);
  });
  check(lang + ': source clicks and restored hashes open notes and sources, then focus and scroll', () => {
    const hash = lang === 'en' ? '#sources' : '#fuentes';
    const f = fixture(lang); f.win.location.hash = hash; f.run();
    assert(f.notes.open && f.sources.open); assert.equal(f.doc.activeElement, f.summary);
    assert.equal(f.sources.scrolls, 1);
    for (const action of [() => f.clickSources(), () => f.emit('hashchange'),
                          () => f.emit('pageshow', { persisted: true })]) {
      f.notes.open = f.sources.open = false;
      const scrolls = f.sources.scrolls;
      action();
      assert(f.notes.open && f.sources.open);
      assert.equal(f.doc.activeElement, f.summary);
      assert.equal(f.sources.scrolls, scrolls + 1);
    }
  });
  check(lang + ': printing opens nested folds and restores only folds it opened', () => {
    const f = fixture(lang); f.run();
    assert(!f.notes.open && !f.sources.open);
    f.emit('beforeprint'); assert(f.notes.open && f.sources.open);
    f.emit('afterprint'); assert(!f.notes.open && !f.sources.open);
    f.notes.open = true;
    f.emit('beforeprint'); assert(f.notes.open && f.sources.open);
    f.emit('afterprint'); assert(f.notes.open && !f.sources.open);
    f.notes.open = false; f.sources.open = true;
    f.emit('beforeprint'); assert(f.notes.open && f.sources.open);
    f.emit('afterprint'); assert(!f.notes.open && f.sources.open);
  });
}
check('calculator initialization failure leaves controls disabled', () => {
  const f = fixture('es', 'calculator');
  assert.throws(() => f.run());
  assert(f.controls.filter(c => !/^estimate-/.test(c.id || '')).every(c => c.disabled));
  assert(f.elements.get('estimate-open').hidden && f.elements.get('estimate-form').hidden);
});
check('header follows scrolling after successful initialization', () => {
  const f = fixture(); f.run();
  assert(f.html.classList.contains('header-ready'));
  assert(!f.html.classList.contains('bar-on'));
  f.scroll(950); assert(f.html.classList.contains('bar-on'));
});
check('header initialization failure never enables hiding', () => {
  const f = fixture('es', 'header'); assert.throws(() => f.run());
  assert(!f.html.classList.contains('header-ready'));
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
check('named logo loops wait for fonts, keep 32 px per second on resize and pause off screen', () => {
  for (const observer of [false, true]) {
    let ready, callback, observed, width = 3031.22;
    const handlers = {}, values = {};
    const row = { getBoundingClientRect: () => ({ width }) };
    const strip = { classList: classes(''), style: { setProperty: (key, value) => { values[key] = value; } },
      querySelector: selector => selector === '.logo-row' ? row : null };
    const document = { documentElement: { classList: classes('') }, fonts: { ready: { then(fn) { ready = fn; } } },
      querySelector: () => null, querySelectorAll: selector => selector === '.logo-strip' ? [strip] : [], addEventListener() {} };
    const window = { requestAnimationFrame: fn => fn(), addEventListener(event, fn) { (handlers[event] ??= []).push(fn); },
      matchMedia: () => ({ matches: true, addEventListener() {} }) };
    if (observer) window.IntersectionObserver = class {
      constructor(fn) { callback = fn; }
      observe(target) { observed = target; }
    };
    runInNewContext(script, { document, window });
    assert.equal(values['--logo-duration'], undefined);
    ready();
    assert.equal(parseFloat(values['--logo-duration']) * 32, width);
    for (width of [2935.22, 3031.22]) {
      handlers.resize.forEach(fn => fn());
      assert.equal(parseFloat(values['--logo-duration']) * 32, width);
    }
    if (observer) {
      assert.equal(observed, strip);
      callback([{ target: strip, isIntersecting: false }]);
      assert(strip.classList.contains('logo-strip-idle'));
      callback([{ target: strip, isIntersecting: true }]);
      assert(!strip.classList.contains('logo-strip-idle'));
    } else { assert(!strip.classList.contains('logo-strip-idle')); }
  }
});
console.log(`${passed} behavior checks passed. Browser rendering and native range behavior are not tested.`);
