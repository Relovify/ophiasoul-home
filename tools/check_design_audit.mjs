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
  return { contains: name => all.has(name), add: (...names) => names.forEach(name => all.add(name)), remove: name => all.delete(name), toggle: (name, on) => on ? all.add(name) : all.delete(name) };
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
    if (a.class === 'logo-toggle') continue;
    if (!a.id && !['input', 'button'].includes(match[1])) continue;
    const node = input(a);
    node.tag = match[1];
    node.textContent = '';
    Object.defineProperty(node, 'innerHTML', {
      get() { return this._html || ''; },
      set(value) { this._html = value; this.textContent = value.replace(/<[^>]*>/g, ''); },
    });
    node.hidden = 'hidden' in a;
    node.open = 'open' in a;
    node.style = { setProperty(key, value) { this[key] = value; } };
    node.events = {};
    node.children = [];
    node.appendChild = child => { node.children = node.children.filter(item => item !== child); node.children.push(child); return child; };
    node.closest = selector => selector === 'button' && match[1] === 'button' ? node : null;
    node.addEventListener = (event, handler) => { node.events[event] = handler; };
    node.getBoundingClientRect = () => ({ top: 0, bottom: 160, left: 0, width: 240, height: 160 });
    node.focus = () => { doc.activeElement = node; };
    if (a.name === 'company-segment') node.parentElement = { classList: classes('size-card') };
    if (a.id) elements.set(a.id, node);
    if (['input', 'button'].includes(match[1])) controls.push(node);
  }
  const radios = controls.filter(c => c.name === 'company-segment');
  const sourcesId = lang === 'en' ? 'sources' : 'fuentes', methodId = lang === 'en' ? 'assumptions' : 'supuestos';
  const fold = (id, parent) => {
    const summary = { focus(options) { assert(options.preventScroll); assert(target.open && (!parent || parent.open)); doc.activeElement = summary; } };
    const target = {
      id, open: false, scrolls: 0, summary,
      closest: selector => selector === 'details.calculator-notes-fold' ? (parent || target) : null,
      querySelector: selector => selector === 'summary' ? summary : null,
      scrollIntoView() { assert(target.open && (!parent || parent.open)); this.scrolls++; },
    };
    return target;
  };
  const notes = fold(methodId), sources = fold(sourcesId, notes);
  const summary = sources.summary;
  const linkHandlers = {};
  const link = id => ({ addEventListener: (event, handler) => { (linkHandlers[id] ??= {})[event] = handler; } });
  elements.set(sourcesId, sources);
  elements.set(methodId, notes);
  const handlers = {};
  const calcAttrs = attrs(source.match(/<div class="calc dash sample-calc"([^>]+)>/)[1]);
  const calc = {
    classList: classes(''),
    contains: node => controls.includes(node),
    getAttribute: key => calcAttrs[key]?.replaceAll('&quot;', '"').replaceAll('&#x27;', "'").replaceAll('&amp;', '&') ?? null,
    addEventListener: (event, handler) => { handlers[event] = handler; },
    querySelectorAll: selector => selector === 'input, button' ? controls : selector === 'input[name="company-segment"]' ? radios : [],
    querySelector: selector => selector === 'details.calculator-notes-fold' ? notes : null,
  };
  const html = { lang, classList: classes(''), style: { setProperty() {} } }, windowHandlers = {};
  // the header: a mark, the calculator icon, the menu and the call to action; 'header' makes its measuring fail
  const box = width => () => { if (fail === 'header') throw Error('layout unavailable'); return { width, height: 64, top: 0, bottom: 64 }; };
  const rowNode = { children: [180, 44, 774, 116].map(width => ({ getBoundingClientRect: box(width) })), getBoundingClientRect: box(1111) };
  const menu = { open: false, events: {}, addEventListener(event, handler) { this.events[event] = handler; }, contains: () => false,
    querySelector: selector => selector === 'summary' ? { focus() {} } : selector === '.menu-panel' ? { addEventListener() {} } : null };
  const bar = { attrs: { 'data-tone': 'light' }, getAttribute(k) { return this.attrs[k] ?? null; }, setAttribute(k, v) { this.attrs[k] = v; },
    removeAttribute(k) { delete this.attrs[k]; }, hasAttribute(k) { return k in this.attrs; }, getBoundingClientRect: box(1111),
    querySelector: selector => selector === 'details.menu' ? menu : selector === '.bar-row' ? rowNode : null };
  const frames = new Map();
  let frameId = 0, preferenceChanged;
  const preference = { matches: reduced, addEventListener: (event, handler) => { preferenceChanged = handler; } };
  const win = { location: { hash: '' }, scrollY: 0, innerHeight: 900, addEventListener: (event, handler) => { (windowHandlers[event] ??= []).push(handler); }, requestAnimationFrame: fn => fn() };
  win.getComputedStyle = () => ({ columnGap: '20px' });
  const timers = new Map();
  let timerId = 0, wide = true;
  win.setTimeout = (fn, delay) => { assert.equal(delay, 400); timers.set(++timerId, fn); return timerId; };
  win.clearTimeout = id => timers.delete(id);
  win.matchMedia = query => ({ matches: query.includes('min-width') ? wide : query.includes('max-width') ? true : reduced === null ? true : reduced, addEventListener() {} });
  if (observer) win.IntersectionObserver = class { constructor() { if (observer === 'broken') throw Error('observer unavailable'); } observe() {} };
  if (reduced !== null) {
    win.matchMedia = query => query.includes('min-width') ? { matches: wide } : query.includes('max-width') ? { matches: true } : preference;
    win.requestAnimationFrame = fn => { frames.set(++frameId, fn); return frameId; };
    win.cancelAnimationFrame = id => frames.delete(id);
  }
  const doc = {
    addEventListener() {},
    documentElement: html,
    getElementById: id => elements.get(id),
    querySelector: selector => selector === '.calc' ? calc : selector === 'header.bar' ? bar : null,
    querySelectorAll(selector) {
      if (selector.includes(':has(')) throw new SyntaxError('Unsupported selector');
      const linked = selector.match(/^a\[href="#([\w-]+)"\]$/);
      if (linked) return [link(linked[1])];
      if (selector === 'details.fold:not([open])') return [notes, sources].filter(fold => !fold.open);
      return [];
    },
  };
  const context = { document: doc, window: win, Event: class { constructor(type, options) { this.type = type; Object.assign(this, options); } }, Intl: fail === 'calculator' ? { NumberFormat() { throw Error('formatter unavailable'); } } : Intl };
  return {
    controls, radios, elements, html, win, frames, notes, sources, summary, doc, calc, bar, menu,
    model: JSON.parse(calc.getAttribute('data-model')),
    run() { runInNewContext(script, context, { filename: fileURLToPath(new URL('assets/site.js', root)) }); },
    set(id, value) { const target = elements.get(id); target.value = value; handlers.input({ target }); },
    select(value) { const target = radios.find(r => r.value === value); radios.forEach(r => { r.checked = r === target; }); handlers.change({ target }); },
    include(i, checked) { const target = elements.get('include-' + i); target.checked = checked; handlers.change({ target }); },
    step(i, name, end) { const target = elements.get('f-' + name + '-' + i + '-' + end); handlers.click({ target }); },
    toggle() { handlers.toggle?.({}); },
    wide(on) { wide = on; (windowHandlers.resize || []).forEach(fn => fn({})); },
    scroll(y) { win.scrollY = y; this.emit('scroll'); },
    result(id) { return elements.get('r-' + id).textContent; },
    reduce(on) { preference.matches = on; preferenceChanged(); },
    emit(event, details = {}) { (windowHandlers[event] || []).forEach(fn => fn(details)); },
    click(id) { let prevented = false; linkHandlers[id].click({ preventDefault() { prevented = true; } }); assert(prevented); },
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
// One display rule everywhere: whole units with grouped thousands, rounded once from the unrounded model.
const shown = (value, monetary = true) => (monetary ? '$' : '') + Math.round(Number(value.toFixed(2))).toLocaleString('en-US');
for (const lang of ['es', 'en']) {
  const locale = lang === 'es' ? 'es-MX' : 'en-US', currency = lang === 'en' ? 'USD' : 'MXN';
  const assertTotals = (f, segment) => {
    keys.forEach((key, i) => {
      assert.equal(Number(f.elements.get('r-' + key).getAttribute('data-exact')), expected[lang][segment][i], segment + ': ' + key);
      assert.equal(f.result(key), shown(expected[lang][segment][i], !key.endsWith('Hours')), segment + ': ' + key);
    });
  };
  const template = (text, values) => text.replace(/\{(\w+)\}/g, (m, key) => values[key]);
  check(lang + ': all four samples retain exact defaults and page currency through repeated restores', () => {
    const f = fixture(lang);
    assert.equal(f.controls.length, 60);
    assert(!f.controls.some(c => c.type === 'range' || c.classList.contains('slider')), 'no sliders remain');
    const modelControls = f.controls.filter(c => !/^estimate-/.test(c.id || ''));
    assert.equal(modelControls.length, 53);
    assert(modelControls.every(c => c.disabled && c.getAttribute('autocomplete') === 'off'));
    for (const [id, completion] of Object.entries({ email: 'email', first_name: 'given-name', last_name: 'family-name', company_name: 'organization' })) {
      assert.equal(f.elements.get('estimate-' + id).getAttribute('autocomplete'), completion);
    }
    assert.equal(f.radios.filter(r => r.checked)[0].value, 'mid');
    f.run();
    assert(f.radios.find(r => r.value === 'mid').parentElement.classList.contains('is-chosen'));
    for (const segment of Object.keys(expected[lang])) {
      f.select(segment);
      assertTotals(f, segment);
      f.radios.forEach(r => assert.equal(r.parentElement.classList.contains('is-chosen'), r.value === segment));
      const company = f.model.companies[segment];
      f.model.departments.forEach((d, i) => {
        const people = f.elements.get('f-people-' + i), cost = f.elements.get('f-cost-' + i);
        assert.equal(Number(people.max), 3 * Math.max(...company.people));
        assert.equal(Number(cost.value), Math.round(company.costPerHour[i]), 'the field shows whole currency');
        assert.equal(Number(cost.getAttribute('data-cost')), company.costPerHour[i], 'the model keeps the exact default');
        assert.equal(cost.step, '1');
        assert(!people.disabled && !cost.disabled);
        assert(f.elements.get('include-' + i).checked);
        assert(!f.elements.get('department-' + i).open, 'choosing a size never opens a department');
      });
      for (let i = 0; i < 20; i++) f.emit('pageshow', { persisted: true });
      assertTotals(f, segment);
      assert.equal(f.elements.get('micro-limit').hidden, segment !== 'micro');
      assert.equal(f.elements.get('company-sample').textContent, template(f.model.sampleLine, { staff: new Intl.NumberFormat(locale).format(company.staff),
        sales: company.salesText, frontline: new Intl.NumberFormat(locale).format(company.frontline) }));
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
  check(lang + ': closed department summaries keep the live monthly value for every sample', () => {
    const f = fixture(lang); f.run();
    for (const segment of Object.keys(expected[lang])) {
      f.select(segment);
      f.model.departments.forEach((department, i) => {
        assert.equal(f.elements.get('summary-money-' + i).textContent, f.elements.get('row-money-' + i).textContent);
        assert.equal(f.elements.get('share-money-' + i).textContent, f.elements.get('row-money-' + i).textContent);
        assert.equal(f.elements.get('summary-bar-' + i).style.width, f.elements.get('share-bar-' + i).style.width);
      });
    }
    f.include(1, false);
    assert.equal(f.elements.get('summary-money-1').textContent, '$0');
    assert.equal(f.elements.get('row-saved-1').textContent, '0');
  });
  check(lang + ': no path, horizon, meter or summary bar remains', () => {
    const f = fixture(lang); f.run();
    for (const id of ['path-chart', 'path-horizon', 'path-horizon-18', 'path-horizon-24', 'technical-meter', 'calc-summary', 'summary-money', 'team-hours']) {
      assert(!f.elements.has(id), id);
    }
    assert(!Object.keys(f.model).some(key => key.startsWith('path')));
  });
  check(lang + ': the result updates at once, marks its border, ranks the bars and speaks after 400 ms', () => {
    const f = fixture(lang); f.run();
    assert.equal(f.timers.size, 0, 'the first render is silent');
    assert(!f.calc.classList.contains('is-updated'));
    const order = () => f.elements.get('department-shares').children.map(child => child.id);
    const ranked = () => f.model.departments.map((_, i) => ({ i, v: Number(f.elements.get('share-' + i).getAttribute('data-value')) }))
      .sort((a, b) => b.v - a.v || a.i - b.i).map(row => 'share-' + row.i);
    assert.deepEqual(order(), ranked());
    const last = order()[6].slice(6);
    f.set('f-people-' + last, String(Number(f.elements.get('f-people-' + last).max)));
    assert.equal(order()[0], 'share-' + last, 'a grown department moves to the top');
    assert.deepEqual(order(), ranked());
    assert(f.calc.classList.contains('is-updated'));
    assert.equal(f.timers.size, 1);
    assert.equal(f.elements.get('calculator-status').textContent, '');
    f.flushStatus();
    assert(!f.calc.classList.contains('is-updated'));
    assert.equal(f.elements.get('calculator-status').textContent, template(f.model.labels['result-updated'],
      { value: f.result('savedValue'), hours: f.result('savedHours') }));
    for (let i = 0; i < 7; i++) f.include(i, false);
    f.flushStatus();
    assert.equal(f.elements.get('calculator-status').textContent, f.model.labels['result-empty']);
    assert(!f.elements.get('calculator-empty').hidden && f.elements.get('result-figures').hidden);
    assert.equal(f.frames.size, 0, 'the result never counts up');
  });
  check(lang + ': the result stays in view on wide screens only when the whole card fits', () => {
    const f = fixture(lang); f.run();
    assert(f.calc.classList.contains('result-fits'));
    f.elements.get('calculator-results').getBoundingClientRect = () => ({ height: 2000 });
    f.toggle();
    assert(!f.calc.classList.contains('result-fits'));
    f.elements.get('calculator-results').getBoundingClientRect = () => ({ height: 160 });
    f.wide(false); assert(!f.calc.classList.contains('result-fits'));
    f.wide(true); assert(f.calc.classList.contains('result-fits'));
  });
  check(lang + ': include checkboxes exclude departments, disable their fields and preserve their values', () => {
    const f = fixture(lang); f.run();
    const before = f.result('savedValue'), company = f.model.companies.mid;
    f.include(0, false);
    assert(f.elements.get('f-people-0').disabled && f.elements.get('f-cost-0').disabled);
    assert(['down', 'up'].every(end => f.elements.get('f-people-0-' + end).disabled && f.elements.get('f-cost-0-' + end).disabled));
    assert(f.elements.get('department-0').classList.contains('is-excluded'));
    assert(f.elements.get('share-0').hidden);
    assert.equal(f.elements.get('row-money-0').textContent, '$0');
    assert.equal(Number(f.elements.get('f-people-0').value), company.people[0], 'the value is kept');
    const saved = company.people.reduce((sum, n, i) => sum + (i ? n * f.model.hoursPerMonth * f.model.departments[i].firstYearRate * company.costPerHour[i] : 0), 0);
    assert.equal(f.result('savedValue'), shown(saved));
    f.include(0, true); assert.equal(f.result('savedValue'), before);
    for (let i = 0; i < 7; i++) f.include(i, false);
    assert.equal(f.result('savedValue'), '$0');
    assert.equal(f.result('technicalHours'), '0');
    for (let i = 0; i < 7; i++) assert.equal(f.elements.get('share-bar-' + i).style.width, '0.00%');
    f.select('micro');
    assert(!f.elements.get('f-people-5').disabled);
    assert.equal(Number(f.elements.get('f-people-5').value), 0);
    f.step(5, 'people', 'up');
    assert.equal(Number(f.elements.get('f-people-5').value), 0.5);
    assert.notEqual(f.elements.get('row-money-5').textContent, '$0');
  });
  check(lang + ': steppers move people by 0.5 and cost by one currency step, within bounds, without animation', () => {
    const f = fixture(lang, '', false); f.run();
    f.select('micro');
    assert(f.elements.get('f-people-5-down').disabled, 'nothing below zero');
    f.step(5, 'people', 'down'); assert.equal(Number(f.elements.get('f-people-5').value), 0);
    for (let i = 0; i < 10; i++) f.step(5, 'people', 'up');
    assert.equal(Number(f.elements.get('f-people-5').value), 5);
    f.select('mid');
    const people = f.elements.get('f-people-0'), max = Number(people.max);
    f.set('f-people-0', String(max - 0.5)); f.step(0, 'people', 'up'); f.step(0, 'people', 'up');
    assert.equal(Number(people.value), max); assert(f.elements.get('f-people-0-up').disabled);
    const cost = f.elements.get('f-cost-0'), step = lang === 'en' ? 1 : 5;
    assert.equal(Number(f.elements.get('f-cost-0-up').getAttribute('data-delta')), step);
    const exact = Number(cost.getAttribute('data-cost'));
    f.step(0, 'cost', 'up');
    const moved = Number(cost.getAttribute('data-cost'));
    assert.equal(moved, Math.round((exact + step) / step) * step, 'a press snaps to the currency step');
    assert.equal(cost.value, String(Math.round(moved)));
    f.step(0, 'cost', 'down'); assert.equal(Number(cost.getAttribute('data-cost')), moved - step);
    for (let i = 0; i < 1000; i++) f.step(0, 'cost', 'down');
    assert(Number(cost.getAttribute('data-cost')) >= Number(cost.min) && Number(cost.getAttribute('data-cost')) < Number(cost.min) + step);
    assert(f.elements.get('f-cost-0-down').disabled || Number(cost.getAttribute('data-cost')) > Number(cost.min));
    assert.equal(f.frames.size, 0, 'calculator does not animate');
  });
  check(lang + ': typed bounds and steps keep the last estimate with an inline error and keep exact untouched costs', () => {
    const f = fixture(lang); f.run();
    const before = keys.map(key => f.result(key));
    for (const id of ['f-people-0', 'f-cost-0']) {
      const field = f.elements.get(id), error = f.elements.get('error-' + id);
      for (const value of ['', '-', '1e', String(Number(field.max) + 1), String(Number(field.min) - 1), '1.23']) {
        f.set(id, value);
        assert.deepEqual(keys.map(key => f.result(key)), before, id + ': ' + value);
        assert.equal(field.getAttribute('aria-invalid'), 'true');
        assert(!error.hidden && error.textContent.includes(field.max), id + ': ' + value);
      }
    }
    assert.equal(f.timers.size, 0, 'an invalid draft is never announced');
    f.set('f-people-0', '2.5');
    assert.equal(f.elements.get('f-people-0').getAttribute('aria-invalid'), 'false');
    assert(f.elements.get('error-f-people-0').hidden);
    assert.notDeepEqual(keys.map(key => f.result(key)), before);
    const untouched = f.model.companies.mid.costPerHour[1];
    f.set('f-cost-0', '100');
    assert.equal(Number(f.elements.get('f-cost-0').getAttribute('data-cost')), 100);
    assert.equal(Number(f.elements.get('f-cost-1').getAttribute('data-cost')), untouched);
    assert.equal(f.timers.size, 1);
    f.flushStatus();
    assert(f.elements.get('calculator-status').textContent.includes(f.result('savedValue')));
    for (const segment of Object.keys(expected[lang])) {
      f.select(segment);
      for (const name of ['people', 'cost']) {
        const fields = f.model.departments.map((_, i) => f.elements.get('f-' + name + '-' + i));
        assert.equal(new Set(fields.map(r => Number(r.min))).size, 1);
        assert.equal(new Set(fields.map(r => Number(r.max))).size, 1);
      }
    }
  });
  check(lang + ': persisted pageshow reads radio, checkbox and number controls before recalculating', () => {
    const f = fixture(lang); f.run();
    // Change DOM controls without dispatching input/change. Script state still contains mid-market.
    f.radios.forEach(r => { r.checked = r.value === 'small'; });
    const company = f.model.companies.small;
    company.people.forEach((n, i) => {
      f.elements.get('f-people-' + i).value = String(n);
      f.elements.get('f-cost-' + i).value = String(Math.round(company.costPerHour[i]));
      f.elements.get('f-cost-' + i).setAttribute('data-cost', String(company.costPerHour[i]));
    });
    f.elements.get('f-people-0').value = '2.5';
    f.elements.get('f-cost-0').value = lang === 'en' ? '40' : '600';
    f.elements.get('include-3').checked = false;
    f.emit('pageshow', { persisted: false }); assertTotals(f, 'mid');
    f.emit('pageshow', { persisted: true });
    let savedHours = 0, savedValue = 0, technicalHours = 0, technicalValue = 0;
    company.people.forEach((n, i) => {
      const people = i === 3 ? 0 : i === 0 ? 2.5 : n;
      const hourly = i === 0 ? (lang === 'en' ? 40 : 600) : company.costPerHour[i];
      savedHours += people * f.model.hoursPerMonth * f.model.departments[i].firstYearRate;
      savedValue += people * f.model.hoursPerMonth * f.model.departments[i].firstYearRate * hourly;
      technicalHours += people * f.model.hoursPerMonth * f.model.departments[i].automationScore;
      technicalValue += people * f.model.hoursPerMonth * f.model.departments[i].automationScore * hourly;
    });
    assert.equal(f.result('savedHours'), shown(savedHours, false));
    assert.equal(f.result('savedValue'), shown(savedValue));
    assert.equal(f.result('annualValue'), shown(savedValue * 12), 'the annual value comes from the unrounded monthly value');
    assert.equal(f.result('technicalHours'), shown(technicalHours, false));
    assert.equal(f.result('technicalValue'), shown(technicalValue));
    assert(f.elements.get('share-3').hidden && f.elements.get('f-people-3').disabled);
    assert(f.elements.get('company-sample').textContent.includes(f.model.companies.small.salesText));
    assert.equal(Number(f.elements.get('f-people-0').max), Math.max(...company.people) * 3);
    const values = keys.map(key => f.result(key));
    f.emit('pageshow', { persisted: true });
    assert.deepEqual(keys.map(key => f.result(key)), values);
  });
  check(lang + ': source and method links and restored hashes open their folds, then focus and scroll', () => {
    const sourcesId = lang === 'en' ? 'sources' : 'fuentes', methodId = lang === 'en' ? 'assumptions' : 'supuestos';
    const f = fixture(lang); f.win.location.hash = '#' + sourcesId; f.run();
    assert(f.notes.open && f.sources.open); assert.equal(f.doc.activeElement, f.summary);
    assert.equal(f.sources.scrolls, 1);
    assert.equal(f.notes.scrolls, 0, 'a sources hash does not scroll to the method');
    for (const action of [() => f.click(sourcesId), () => f.emit('hashchange'), () => f.emit('pageshow', { persisted: true })]) {
      f.notes.open = f.sources.open = false;
      const scrolls = f.sources.scrolls;
      action();
      assert(f.notes.open && f.sources.open);
      assert.equal(f.doc.activeElement, f.summary);
      assert.equal(f.sources.scrolls, scrolls + 1);
    }
    f.notes.open = f.sources.open = false;
    f.click(methodId);
    assert(f.notes.open && !f.sources.open, 'the method link opens the method only');
    assert.equal(f.doc.activeElement, f.notes.summary);
    assert.equal(f.notes.scrolls, 1);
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
check('the header stays shown before and after scrolling once initialized', () => {
  const f = fixture(); f.run();
  assert(f.html.classList.contains('js'));
  for (const y of [0, 950]) {
    f.scroll(y);
    for (const token of ['header-ready', 'bar-on']) assert(!f.html.classList.contains(token), token);
  }
});
check('header initialization failure leaves the plain disclosure', () => {
  const f = fixture('es', 'header'); assert.throws(() => f.run());
  assert(!f.html.classList.contains('js'));
  assert(!f.bar.attrs['data-wide'] && f.bar.attrs['data-wide'] !== '');
  assert(!f.menu.open);
});

check('home outcomes stay visible and capability icons retain real controls', () => {
  for (const prefix of ['', 'en/']) {
    const source = readFileSync(new URL(prefix + 'index.html', root), 'utf8');
    assert.equal([...source.matchAll(/class="outcome-toggle"/g)].length, 0);
    assert.equal([...source.matchAll(/class="outcome-card float-card"/g)].length, 3);
    assert.equal([...source.matchAll(/class="capability-icon"/g)].length, 9);
    assert.equal([...source.matchAll(/class="ml-prog"/g)].length, 6);
    assert(!/class="fill"|log-tick|log-bar/.test(source));
  }
});
check('removed decorative controllers cannot opt content into hidden states', () => {
  for (const token of ['motion-reveal', 'motion-visible', 'motion-shining', 'button-shine', 'section-tabs', '--band-opacity']) {
    assert(!script.includes(token), token);
  }
});
check('connector light pauses offscreen and fills enter once without hiding result text', () => {
  const controller = script.slice(script.indexOf('  var motionTargets ='), script.indexOf('  var deferredGears ='));
  assert(controller.startsWith('  var motionTargets ='));
  let callback, visibility;
  const targets = Array.from({ length: 4 }, () => ({ classList: classes(''), getBoundingClientRect: () => ({ top: 100, bottom: 300 }) }));
  const observed = [];
  const document = { hidden: false, querySelectorAll: () => targets,
    addEventListener(name, fn) { assert.equal(name, 'visibilitychange'); visibility = fn; } };
  const window = { innerHeight: 900, IntersectionObserver: class {
    constructor(fn, options) { callback = fn; assert.equal(options.threshold, .15); }
    observe(target) { observed.push(target); }
  } };
  runInNewContext(controller, { document, window, Array });
  assert.deepEqual(observed, targets);
  for (const target of targets) {
    assert(target.classList.contains('fill-ready'));
    callback([{ target, isIntersecting: true }]);
    assert(target.classList.contains('motion-active'));
    assert(target.classList.contains('has-entered'));
    callback([{ target, isIntersecting: false }]);
    assert(!target.classList.contains('motion-active'));
    assert(target.classList.contains('has-entered'));
  }
  document.hidden = true; visibility();
  assert(targets.every(target => !target.classList.contains('motion-active')));
  document.hidden = false; visibility();
  assert(targets.every(target => target.classList.contains('motion-active')));
  assert(!controller.includes('target.hidden'));
});
check('named logo loops start before fonts, keep 32 px per second on resize and pause off screen', () => {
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
    assert.equal(parseFloat(values['--logo-duration']) * 32, width);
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
console.log(`${passed} behavior checks passed. Browser rendering is tested by check_calculator_ux.mjs and check_touch_scroll.mjs.`);
