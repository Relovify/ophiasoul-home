// Offline request-form contract and validation checks. All fetch calls are stubs.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';

const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');
const sources = [read('solicitud.html'), read('en/request.html')];
const decode = value => value.replaceAll('&amp;', '&').replaceAll('&#x27;', "'").replaceAll('&#39;', "'").replaceAll('&quot;', '"').replaceAll('&lt;', '<').replaceAll('&gt;', '>');
const attrs = tag => Object.fromEntries([...tag.matchAll(/([\w-]+)="([^"]*)"/g)].map(m => [m[1], decode(m[2])]));
const configs = sources.map(source => JSON.parse(source.match(/<script type="application\/json" id="cfg">(.*?)<\/script>/s)[1]));
const controls = sources.map(source => [...source.matchAll(/<(input|textarea|select)\b([^>]*\bdata-field\b[^>]*)>/g)].map(m => ({ tag: m[1], ...attrs(m[2]) })));
const contractAttrs = list => list.map(({ tag, id, name, type, maxlength, autocomplete, 'aria-describedby': description }) => ({ tag, id, name, type, maxlength, autocomplete, description }));
assert.deepEqual(contractAttrs(controls[0]), contractAttrs(controls[1]));
assert.deepEqual(sources.map(source => [...source.matchAll(/<option value="([^"]*)"/g)].map(m => m[1]))[0], sources.map(source => [...source.matchAll(/<option value="([^"]*)"/g)].map(m => m[1]))[1]);
assert.equal(configs[0].form_id, configs[1].form_id);
assert.equal(configs[0].tags, configs[1].tags);
assert.equal(configs[1].endpoint, undefined, 'private endpoint stays in its existing file');
assert.equal(configs[1].endpoint_page, '../solicitud.html');
assert.match(sources[0], /<a class="lang-to" href="en\/request" hreflang="en"/);
assert.match(sources[1], /<a class="lang-to" href="\.\.\/solicitud" hreflang="es"/);
for (const source of sources) {
  assert.match(source, /<meta name="robots" content="noindex">/);
  assert.equal([...source.matchAll(/data-n="\d\d"/g)].length, 6);
}
const booking = source => source.match(/<a class="cta cta-head has-short" href="([^"]+)"/)[1];
assert.equal(booking(sources[0]), booking(sources[1]));
console.log('PASS form twins retain field constraints, option values, six questions, booking link, noindex and reciprocal switches');

function element(attributes = {}) {
  return {
    attributes, value: '', textContent: '', hidden: false, checked: false,
    classList: { toggle() {}, add() {} },
    getAttribute(key) { return this.attributes[key] ?? null; },
    hasAttribute(key) { return key in this.attributes; },
    setAttribute(key, value) { this.attributes[key] = value; },
    removeAttribute(key) { delete this.attributes[key]; },
    focus() {}, select() {}, querySelectorAll() { return []; },
  };
}

function fixture(language, outcome = 'ok', configFails = false) {
  const source = sources[language], cfg = configs[language], calls = [], timers = new Map();
  const sections = [...source.matchAll(/<section class="step float-card"([^>]*)>/g)].map(m => element(attrs(m[1])));
  const error = element(), button = element(), review = element(), count = element(), card = element();
  sections.forEach(section => { section.querySelector = selector => selector === '.err' ? error : button; });
  const fields = controls[language].map(control => {
    const field = Object.assign(element(control), { name: control.name, tagName: control.tag.toUpperCase() });
    field.closest = () => sections[control.name === 'first_name' ? 1 : 2];
    if (field.tagName === 'SELECT') {
      const select = source.match(/<select[^>]*name="employees_band".*?<\/select>/s)[0];
      field.options = [...select.matchAll(/<option[^>]*>(.*?)<\/option>/g)].map(m => ({ text: decode(m[1]) }));
      field.selectedIndex = 0;
    }
    return field;
  });
  const byName = Object.fromEntries(fields.map(field => [field.name, field]));
  const consentAttrs = attrs(source.match(/<fieldset class="consents"[^>]*>/)[0]);
  const consents = element(consentAttrs);
  const emailConsent = element(), phoneConsent = element();
  emailConsent.attributes['data-label'] = 'Email'; phoneConsent.attributes['data-label'] = 'WhatsApp';
  const nodes = { cfg: { textContent: JSON.stringify(cfg) }, consents, err: error, rev: review, consent_email: emailConsent, consent_whatsapp: phoneConsent, 'done-sent': element(), 'done-mail': element(), 'fallback-text': element() };
  const document = {
    documentElement: element(),
    getElementById: id => nodes[id],
    querySelector(selector) {
      if (selector === '.count') return count;
      if (selector === '.card') return card;
      if (selector.startsWith('[name=')) return byName[selector.slice(6, -1)];
      return button;
    },
    querySelectorAll(selector) {
      if (selector === '.step') return sections;
      if (selector === '[data-field]') return fields;
      if (selector === '[data-consent]') return [emailConsent, phoneConsent];
      return [];
    },
    addEventListener() {}, execCommand() {},
    createElement() { return { textContent: '', get innerHTML() { return this.textContent; } }; },
  };
  const location = { origin: 'https://example.invalid', pathname: language ? '/en/request' : '/solicitud' };
  const fetch = async (url, options = {}) => {
    calls.push({ url, options });
    if (url === cfg.endpoint_page) {
      if (configFails) throw Error('Fixture config failure');
      return { ok: true, text: async () => sources[0] };
    }
    assert.equal(url, configs[0].endpoint, 'both forms use the existing endpoint');
    if (outcome === 'reject') throw Error('Fixture request failure');
    return { ok: outcome !== 'http-error', text: async () => outcome === 'test' ? 'test request' : 'accepted' };
  };
  class DOMParser {
    parseFromString(text) {
      const config = text.match(/<script type="application\/json" id="cfg">(.*?)<\/script>/s)[1];
      return { getElementById: () => ({ textContent: config }) };
    }
  }
  const context = { document, location, fetch, DOMParser, URLSearchParams, navigator: {}, localStorage: { removeItem() {} }, window: { scrollTo() {} }, setTimeout(fn, delay) { const id = timers.size + 1; timers.set(id, { fn, delay }); return id; }, clearTimeout(id) { timers.delete(id); } };
  let script = [...source.matchAll(/<script>(.*?)<\/script>/gs)].at(-1)[1];
  script = script.replace("load(); show(0); document.documentElement.classList.add('js');", 'globalThis.formTest = { payload: payload, send: send };');
  runInNewContext(script, context);
  return { ...context.formTest, calls, fields: byName, nodes, error, button, timers };
}

const expectedKeys = ['answers_text', 'channel', 'company_name', 'consent_email', 'consent_whatsapp', 'email', 'employees_band', 'first_name', 'form_id', 'industry', 'it_contact', 'language', 'last_name', 'phone', 'process_named', 'source_url', 'submitted_at', 'tags'];
const settle = async () => { for (let i = 0; i < 15; i++) await Promise.resolve(); };
for (const language of [0, 1]) {
  const f = fixture(language);
  assert.equal(f.calls.length, 0, 'opening the form makes no configuration or submission request');
  assert.deepEqual(Object.keys(f.payload()).sort(), expectedKeys);
  assert.equal(f.payload().language, language ? 'en' : 'es');
  assert.equal(f.payload().source_url, 'https://example.invalid' + (language ? '/en/request' : '/solicitud'));
  f.send(); assert.equal(f.error.textContent, configs[language].t.need);
  f.fields.first_name.value = 'Fixture'; f.fields.email.value = 'fixture@example.invalid';
  f.send(); assert.equal(f.error.textContent, attrs(sources[language].match(/<fieldset class="consents"[^>]*>/)[0])['data-need-process']);
  f.fields.process_named.value = 'Fixture process';
  f.send(); assert.equal(f.error.textContent, f.nodes.consents.getAttribute('data-need'));
  f.nodes.consent_email.checked = true; f.nodes.consent_whatsapp.checked = true;
  f.send(); assert.equal(f.error.textContent, f.nodes.consents.getAttribute('data-need-phone'));
  assert.equal(f.calls.filter(call => call.options.method === 'POST').length, 0);
  assert.equal(f.calls.length, 0, 'configuration lookup also waits for valid input and consent');
  f.nodes.consent_whatsapp.checked = false;
  f.send(); await settle();
  const posts = f.calls.filter(call => call.options.method === 'POST');
  assert.equal(posts.length, 1);
  assert.deepEqual([...posts[0].options.body.keys()].sort(), expectedKeys);
  assert.equal(posts[0].options.body.get('consent_email'), 'yes');
  assert.equal(posts[0].options.body.get('consent_whatsapp'), 'no');
  assert.equal(f.nodes['done-sent'].hidden, false);
  console.log('PASS ' + (language ? 'en' : 'es') + ': identical 18 payload keys, page source, validation gates and stubbed successful submission');
}
for (const outcome of ['reject', 'http-error', 'test', 'ok']) {
  const f = fixture(1, outcome, outcome === 'ok');
  f.fields.first_name.value = 'Fixture'; f.fields.email.value = 'fixture@example.invalid';
  f.fields.process_named.value = 'Fixture process'; f.nodes.consent_email.checked = true;
  f.send(); await settle();
  assert.equal(f.nodes['done-sent'].hidden, true);
  assert.equal(f.nodes['done-mail'].hidden, false);
  assert.equal(f.button.disabled, false);
}
console.log('PASS English fallback handles request rejection, HTTP errors, test responses and unavailable local configuration');
console.log('No network requests were made.');
