import assert from 'node:assert/strict';
import { withBrowser, leadRoute } from './check_flow_labels.mjs';

const pinned = { es: [[75, 9624], [150, 28675], [1203, 204135], [9843, 2014641]], en: [[60, 2429], [142, 5718], [679, 31925], [21910, 1286024]] };
const required = 'form_id tags language source_url submitted_at email segment horizon_months saved_hours_month saved_value_month annual_value technical_hours_month currency answers_text'.split(' ');
const optional = 'first_name last_name company_name consent_email'.split(' ');

await withBrowser(async ({ context, base }) => {
  const page = await context.newPage();
  let run = 0;
  let mode = 'success', requests = [], hanging = [], vendorRequests = [];
  page.on('request', request => { if (request.url().includes('/assets/vendor/')) vendorRequests.push(request); });
  await page.route(leadRoute, async route => {
    requests.push(route.request());
    if (mode === 'abort') return route.abort();
    if (mode === 'hang') { await new Promise(resolve => hanging.push(resolve)); return route.abort().catch(() => {}); }
    return route.fulfill({ status: 200, contentType: 'application/json', body: '{"status":"Success: test request received"}' });
  });
  for (const lang of ['es', 'en']) {
    for (const [i, segment] of ['micro', 'small', 'mid', 'enterprise'].entries()) {
      for (const filled of [true, false]) {
        vendorRequests = [];
        await page.goto(`${base}/${lang === 'en' ? 'en/' : ''}caio.html?run=${++run}#calculator-results`);
        await page.locator(`label[for="segment-${segment}"]`).click();
        assert.equal(await page.locator('[id^="path-horizon"]').count(), 0);
        await page.locator('#estimate-open').click();
        assert.equal(await page.locator('#estimate-open').getAttribute('aria-expanded'), 'true');
        assert(await page.locator('#estimate-email').evaluate(input => input === document.activeElement));
        await page.locator('#estimate-submit').click();
        assert.equal(requests.length, 0);
        assert.equal(vendorRequests.length, 0);
        assert.equal(await page.locator('#estimate-email').getAttribute('aria-invalid'), 'true');
        assert.equal(await page.locator('#estimate-email-error').textContent(), lang === 'es' ? 'Escribe un correo de trabajo válido.' : 'Enter a valid work email address.');
        await page.locator('#estimate-email').fill('invalid');
        await page.locator('#estimate-submit').click();
        assert.equal(requests.length, 0);
        await page.locator('#estimate-email').fill('estimate@example.test');
        if (filled) {
          for (const [key, value] of Object.entries({ first_name: ' Sample ', last_name: ' Contact ', company_name: ' Example Company ' })) await page.locator('#estimate-' + key).fill(value);
          await page.locator('#estimate-consent').check();
        }
        const download = page.waitForEvent('download');
        await page.locator('#estimate-submit').click();
        assert.equal((await download).suggestedFilename(), lang === 'es' ? 'ophiasoul-estimacion.pdf' : 'ophiasoul-estimate.pdf');
        assert.equal(requests.length, 1);
        const request = requests.pop();
        assert.equal(request.method(), 'POST');
        assert.match(request.headers()['content-type'], /^application\/x-www-form-urlencoded/);
        assert(!request.postData().startsWith('{'));
        const body = new URLSearchParams(request.postData());
        assert.deepEqual([...body.keys()].sort(), [...required, ...(filled ? optional : [])].sort());
        for (const value of body.values()) { assert(value.length); assert.equal(value, value.trim()); }
        assert.equal(body.get('form_id'), 'calculadora-c1');
        assert.equal(body.get('tags'), 'calculadora');
        assert.equal(body.get('language'), lang);
        assert.equal(body.get('segment'), segment);
        assert.equal(body.get('currency'), lang === 'es' ? 'MXN' : 'USD');
        // No horizon control remains; the key keeps the former default so the CRM mapping still holds.
        assert.equal(body.get('horizon_months'), '24');
        assert(!body.get('source_url').includes('#'));
        assert.match(body.get('submitted_at'), /^\d{4}-\d\d-\d\dT.*Z$/);
        assert(Number.isFinite(Date.parse(body.get('submitted_at'))));
        assert.match(body.get('answers_text'), / · /);
        assert(!/[\r\n]/.test(body.get('answers_text')));
        for (const key of ['saved_hours_month', 'saved_value_month', 'annual_value', 'technical_hours_month']) assert.match(body.get(key), /^\d+$/);
        assert.equal(Number(body.get('saved_hours_month')), pinned[lang][i][0]);
        assert.equal(Number(body.get('saved_value_month')), pinned[lang][i][1]);
        for (const [key, id] of Object.entries({ saved_hours_month: 'savedHours', saved_value_month: 'savedValue', annual_value: 'annualValue', technical_hours_month: 'technicalHours' })) {
          assert.equal(body.get(key), await page.locator('#r-' + id).getAttribute('data-exact'));
        }
        if (filled) assert.equal(body.get('consent_email'), 'yes');
        await page.waitForFunction(() => document.querySelector('#estimate-status').textContent.length > 0);
        assert.equal(await page.locator('#estimate-status').textContent(), lang === 'es' ? 'Tu PDF está listo.' : 'Your PDF is ready.');
      }
    }
    for (mode of ['abort', 'hang', 'success']) {
      await page.goto(`${base}/${lang === 'en' ? 'en/' : ''}caio.html`);
      await page.locator('#estimate-open').click();
      await page.locator('#estimate-email').fill('estimate@example.test');
      const download = page.waitForEvent('download', { timeout: 15000 });
      await page.locator('#estimate-submit').click();
      await download;
      assert.equal(requests.length, 1);
      requests = [];
      assert(!/received|stored|recibimos|recibido|guardad|almacenad/i.test(await page.locator('.estimate-download').innerText()));
      hanging.splice(0).forEach(resolve => resolve());
    }
  }
  console.log('PASS: ES/EN form encoding, exact keys, optional fields, all eight pinned totals, invalid email, and download on aborted, hanging and test-response POSTs.');
});
