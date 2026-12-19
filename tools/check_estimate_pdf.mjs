import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { withBrowser, interceptLead, root } from './check_flow_labels.mjs';

const require = createRequire(import.meta.url);
const PDFLib = require(join(root, 'assets/vendor/pdf-lib.min.js'));
const { PDFDocument } = PDFLib;

async function offlinePdfCheck() {
  const source = await readFile(join(root, 'src/site.js'), 'utf8');
  const start = source.indexOf('    async function estimatePdf(estimate) {');
  const end = source.indexOf("\n    el('estimate-open').hidden", start);
  assert(start >= 0 && end > start);
  const fontkit = require(join(root, 'assets/vendor/fontkit.umd.min.js'));
  const decode = value => value.replace(/<[^>]+>/g, '').replaceAll('&amp;', '&').replaceAll('&#x27;', "'").replaceAll('&quot;', '"');
  for (const english of [false, true]) {
    const model = JSON.parse(await readFile(join(root, 'content/data/calculator-' + (english ? 'en-US' : 'es-MX') + '.json'), 'utf8'));
    const html = await readFile(join(root, english ? 'en/caio.html' : 'caio.html'), 'utf8');
    const locale = model.locale, currency = model.currency;
    const num = new Intl.NumberFormat(locale, { maximumFractionDigits: 0 });
    const decimals = new Intl.NumberFormat(locale, { maximumFractionDigits: 2 });
    // One display rule: whole units, from the same helpers the page uses.
    const helperStart = source.indexOf('    var exactWhole = function');
    const helperEnd = source.indexOf('    var putFigure', helperStart);
    assert(helperStart >= 0 && helperEnd > helperStart);
    const { moneyText, hoursText } = new Function('num', source.slice(helperStart, helperEnd) + '; return { moneyText: moneyText, hoursText: hoursText };')(num);
    assert.equal(moneyText(31924.6), '$31,925');
    const estimateTitle = english ? 'Estimate of the time and money AI can win back' : 'Estimación de tiempo y dinero recuperable con IA';
    const gross = decode(html.match(/<p class="gross-value-note">([^<]+)<\/p>/s)[1]);
    const booking = decode(html.match(/<a class="cta" href="([^"]+)"/)[1]);
    const document = { querySelector(selector) {
      if (selector === 'script[src$="site.js"]') return { src: 'http://localhost/assets/site.js' };
      if (selector === '.bar a.cta') return { href: booking };
      throw Error('Unexpected selector: ' + selector);
    } };
    const localFetch = async url => {
      assert.equal(url.origin, 'http://localhost');
      const bytes = await readFile(join(root, url.pathname));
      return { ok: true, arrayBuffer: async () => bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength) };
    };
    const labels = Object.fromEntries([...String(await readFile(join(root, english ? 'content/en/caio.md' : 'content/caio.md'), 'utf8')).matchAll(/^calc ([\w-]+): (.+)$/gm)].map(match => [match[1], match[2]]));
    model.labels = labels;
    assert.equal(gross, labels['result-caution']);
    const pdfFactory = new Function('document', 'window', 'fetch', 'loadPdfLibraries', 'english', 'locale', 'currency', 'decimals', 'moneyText', 'hoursText', 'model', 'estimateTitle', 'return (' + source.slice(start, end).trim() + ');');
    const makePdf = pdfFactory(document, { PDFLib, fontkit }, localFetch, async () => {}, english, locale, currency, decimals, moneyText, hoursText, model, estimateTitle);
    const company = model.companies.mid;
    const rows = model.departments.map((area, i) => ({ name: labels[area.key], people: company.people[i], cost: company.costPerHour[i],
      technical: Math.round(company.people[i] * model.hoursPerMonth * area.automationScore), saved: Math.round(company.people[i] * model.hoursPerMonth * area.firstYearRate),
      value: Math.round(company.people[i] * model.hoursPerMonth * area.firstYearRate * company.costPerHour[i]) }));
    const figure = id => decode(html.match(new RegExp('id="' + id + '"[^>]*>([^<]+)<'))[1]);
    const headlines = [{ label: labels['result-label'], value: figure('r-savedValue') },
      { label: labels['department-hours'], value: figure('r-savedHours') }, { label: labels['annual-label'], value: figure('r-annualValue') }];
    {
      const estimate = { date: new Date('2026-12-05T12:00:00Z'), company_name: 'Example Company', segmentLabel: model.segments.find(segment => segment.key === 'mid').label,
        rows, headlines, columns: [labels.people, labels.cost.replace('{currency}', currency), labels['limit-hours'], labels['department-hours'], labels['department-value']] };
      let lowest = 792;
      const drawn = [];
      const drawText = PDFLib.PDFPage.prototype.drawText;
      PDFLib.PDFPage.prototype.drawText = function (text, options) {
        lowest = Math.min(lowest, options.y);
        drawn.push({ text, ...options });
        return drawText.call(this, text, options);
      };
      let bytes;
      try { bytes = await makePdf(estimate); } finally { PDFLib.PDFPage.prototype.drawText = drawText; }
      assert.equal(drawn.filter(line => line.size === 6.5).map(line => line.text).join(' '), gross + ' ' + labels.rounding);
      // The four steps replace the path chart: message first, then the steps in order.
      const body = drawn.filter(line => line.size === 8).map(line => line.text).join(' ');
      const stepTexts = [labels['reinvest-body'], ...['baseline', 'time', 'use', 'outcome'].map((step, i) => (i + 1) + '. ' + labels[step + '-heading'] + ': ' + labels[step + '-body'])];
      let cursor = -1;
      for (const text of stepTexts) {
        const at = body.indexOf(text);
        assert(at > cursor, 'PDF step missing or out of order: ' + text);
        cursor = at;
      }
      assert(drawn.some(line => line.text === labels['reinvest-heading']), 'PDF lacks the reinvestment heading');
      assert(!drawn.some(line => /A possible path|Un camino posible/.test(line.text)), 'PDF still draws the path');
      for (const stat of headlines) assert(drawn.some(line => line.text === stat.value), 'PDF lacks ' + stat.value);
      // Column headers never collide with the first row, however many lines they wrap to.
      const firstRowIndex = drawn.findIndex(line => line.text === rows[0].name && line.size === 8);
      const headerLines = drawn.slice(0, firstRowIndex).filter(line => line.size === 7);
      assert(firstRowIndex > 0 && headerLines.length >= 6, 'PDF table header missing');
      assert(headerLines.every(line => line.y > drawn[firstRowIndex].y + 7), 'PDF table header overlaps the first row');
      const pdf = await PDFDocument.load(bytes);
      assert.equal(pdf.getPageCount(), 1);
      assert.equal(pdf.getTitle(), estimateTitle);
      assert.deepEqual(pdf.getPage(0).getSize(), { width: 612, height: 792 });
      assert(pdf.getPage(0).node.Annots()?.size() > 0);
      assert(lowest >= 20, 'PDF text extends below the page margin: ' + lowest);
      const titleLines = drawn.filter(line => line.size === 21);
      assert.equal(titleLines.map(line => line.text).join(' '), estimateTitle);
      if (titleLines.length > 1) assert(titleLines.at(-1).text.split(/\s+/).length >= 3, 'PDF title ends with fewer than three words');
      for (const line of titleLines) assert(line.font.widthOfTextAtSize(line.text, line.size) <= 468, 'PDF title exceeds its column');
      const sources = drawn.filter(line => line.size === 6).map(line => line.text).join(' ');
      assert.match(sources, /[.\u2026]$/, 'PDF sources must end with a period or ellipsis');
      const completeSources = sources.replace(/ \u2026$/, '');
      assert(model.sources.some((_, i) => model.sources.slice(0, i + 1).map(source => source.title).join(' · ') === completeSources), 'PDF sources end inside an item');
      if (sources.endsWith('…')) assert.notEqual(completeSources, model.sources.map(source => source.title).join(' · '));
      else assert.equal(sources, model.sources.map(source => source.title).join(' · '));
      console.log(`PASS: offline ${locale}: embedded fonts, one Letter page, balanced title, four steps, whole-unit figures, complete source items, annotation; lowest text y=${lowest}.`);
    }
  }
}

if (process.argv.includes('--offline')) await offlinePdfCheck();
else await withBrowser(async ({ context, base, temporary }) => {
  const page = await context.newPage();
  await interceptLead(page);
  for (const lang of ['es', 'en']) {
    await page.goto(`${base}/${lang === 'en' ? 'en/' : ''}caio.html`);
    assert.equal(await page.locator('script[src*="/vendor/"]').count(), 0);
    await page.locator('#estimate-open').click();
    await page.locator('#estimate-email').fill('estimate@example.test');
    await page.locator('#estimate-company_name').fill('Example Company');
    assert.equal(await page.locator('[id^="path-horizon"]').count(), 0);
    {
      const download = page.waitForEvent('download');
      await page.locator('#estimate-submit').click();
      const file = await download;
      const path = join(temporary, lang + '.pdf');
      await file.saveAs(path);
      const pdf = await PDFDocument.load(await readFile(path));
      assert.equal(pdf.getPageCount(), 1);
      assert.equal(pdf.getTitle(), lang === 'es' ? 'Estimación de tiempo y dinero recuperable con IA' : 'Estimate of the time and money AI can win back');
      assert.deepEqual(pdf.getPage(0).getSize(), { width: 612, height: 792 });
      assert(pdf.getPage(0).node.Annots()?.size() > 0, 'Booking link annotation missing');
    }
  }
  console.log('PASS: ES/EN PDFs have one US Letter page, localised metadata and a link annotation. Temporary PDFs removed.');
});
