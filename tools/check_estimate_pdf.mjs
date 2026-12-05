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
    const money = new Intl.NumberFormat(locale, { style: 'currency', currency, currencyDisplay: 'narrowSymbol', maximumFractionDigits: 0 });
    const exactWhole = value => Math.round(Number(value.toFixed(2)));
    const headlineStart = source.indexOf('    var headline = function');
    const headlineEnd = source.indexOf('    var figureAttrs', headlineStart);
    const headline = new Function('english', 'num', 'currency', 'exactWhole', source.slice(headlineStart, headlineEnd) + '; return headline;')(english, num, currency, exactWhole);
    const estimateTitle = english ? 'Estimate of the time and money AI can win back' : 'Estimación de tiempo y dinero recuperable con IA';
    const gross = decode(html.match(/<p class="gross-value-note">([^<]+) <a /s)[1]);
    const booking = decode(html.match(/<a class="cta" href="([^"]+)"/)[1]);
    const document = { querySelector(selector) {
      if (selector === 'script[src$="site.js"]') return { src: 'http://localhost/assets/site.js' };
      if (selector === '.gross-value-note') return { firstChild: { textContent: gross + ' ' } };
      if (selector === '.bar a.cta') return { href: booking };
      throw Error('Unexpected selector: ' + selector);
    } };
    const localFetch = async url => {
      assert.equal(url.origin, 'http://localhost');
      const bytes = await readFile(join(root, url.pathname));
      return { ok: true, arrayBuffer: async () => bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength) };
    };
    const pdfFactory = new Function('document', 'window', 'fetch', 'loadPdfLibraries', 'english', 'locale', 'currency', 'decimals', 'hourlyMoney', 'money', 'headline', 'hoursText', 'model', 'estimateTitle', 'return (' + source.slice(start, end).trim() + ');');
    const makePdf = pdfFactory(document, { PDFLib, fontkit }, localFetch, async () => {}, english, locale, currency, decimals, money, money, headline, value => num.format(value) + ' h', model, estimateTitle);
    const labels = Object.fromEntries([...String(await readFile(join(root, english ? 'content/en/caio.md' : 'content/caio.md'), 'utf8')).matchAll(/^calc ([\w-]+): (.+)$/gm)].map(match => [match[1], match[2]]));
    const company = model.companies.mid;
    const rows = model.departments.map((area, i) => ({ name: labels[area.key], people: company.people[i], cost: company.costPerHour[i],
      technical: Math.round(company.people[i] * model.hoursPerMonth * area.automationScore), saved: Math.round(company.people[i] * model.hoursPerMonth * area.firstYearRate),
      value: Math.round(company.people[i] * model.hoursPerMonth * area.firstYearRate * company.costPerHour[i]) }));
    const headlineMarkup = html.match(/<dl class="headline-results">(.*?)<\/dl>/s)[1];
    const headlines = [...headlineMarkup.matchAll(/<dt>(.*?)<\/dt><dd[^>]*>(.*?)<\/dd>/g)].map(match => ({ label: decode(match[1]), value: decode(match[2]) }));
    for (const horizon of [18, 24]) {
      const estimate = { date: new Date('2026-12-05T12:00:00Z'), company_name: 'Example Company', segmentLabel: model.segments.find(segment => segment.key === 'mid').label,
        rows, headlines, horizon, columns: [labels.people, labels.cost, labels.technical, english ? 'Saved' : 'Ahorradas', english ? '$ a month' : '$ al mes'],
        points: Array.from({ length: horizon + 1 }, (_, month) => ({ month, hours: month * 100 })) };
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
      assert.equal(drawn.filter(line => line.size === 6.5).map(line => line.text).join(' '), gross + ' ' + model.pathCaption);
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
      console.log(`PASS: offline ${locale}, ${horizon} months: embedded fonts, one Letter page, balanced title, complete source items, annotation; lowest text y=${lowest}.`);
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
    for (const horizon of [18, 24]) {
      await page.locator('#path-horizon-' + horizon).check();
      const download = page.waitForEvent('download');
      await page.locator('#estimate-submit').click();
      const file = await download;
      const path = join(temporary, lang + '-' + horizon + '.pdf');
      await file.saveAs(path);
      const pdf = await PDFDocument.load(await readFile(path));
      assert.equal(pdf.getPageCount(), 1);
      assert.equal(pdf.getTitle(), lang === 'es' ? 'Estimación de tiempo y dinero recuperable con IA' : 'Estimate of the time and money AI can win back');
      assert.deepEqual(pdf.getPage(0).getSize(), { width: 612, height: 792 });
      assert(pdf.getPage(0).node.Annots()?.size() > 0, 'Booking link annotation missing');
    }
  }
  console.log('PASS: ES/EN PDFs at both horizons have one US Letter page, localised metadata and a link annotation. Temporary PDFs removed.');
});
