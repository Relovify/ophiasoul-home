import assert from 'node:assert/strict';
import { withBrowser, interceptLead } from './check_flow_labels.mjs';

await withBrowser(async ({ context, base }) => {
  const page = await context.newPage();
  await interceptLead(page);
  for (const lang of ['es', 'en']) {
    for (const width of [375, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(`${base}/${lang === 'en' ? 'en/' : ''}caio.html`);
      await page.waitForFunction(() => !document.querySelector('.slider').disabled);
      const totals = () => page.locator('.headline-results dd').evaluateAll(items => items.map(item => item.dataset.exact));
      for (const segment of ['micro', 'small', 'mid', 'enterprise']) {
        await page.locator('#choose-' + segment).click();
        for (const button of await page.locator('.company-face').all()) {
          const chosen = (await button.getAttribute('data-segment')) === segment;
          assert.equal(await button.getAttribute('aria-pressed'), String(chosen));
          assert.equal(await button.evaluate(el => el.classList.contains('is-chosen')), chosen);
          const size = await button.boundingBox();
          assert(size.width >= 44 && size.height >= 44, 'Segment hit area below 44 px');
          const ratio = await button.evaluate(el => el.querySelector('.company-circle').getBoundingClientRect().width / el.getBoundingClientRect().width);
          assert(Math.abs(ratio - (chosen ? 1 : 0.6)) < 0.02, 'Incorrect visual circle size');
        }
      }
      assert.equal(await page.locator('#toggle-0').getAttribute('aria-expanded'), 'true');
      assert.equal(await page.locator('.department-toggle[aria-expanded="true"]').count(), 1);
      const before = await totals();
      for (const [index, button] of (await page.locator('.department-toggle').all()).entries()) {
        const body = page.locator('#' + await button.getAttribute('aria-controls'));
        const initial = (await button.getAttribute('aria-expanded')) === 'true';
        await button.focus();
        await page.keyboard.press('Enter');
        assert.equal(await button.getAttribute('aria-expanded'), String(!initial));
        assert.equal(await body.isVisible(), !initial);
        assert.equal(await page.locator('#department-summary-' + index).isVisible(), initial);
        await page.keyboard.press('Space');
        assert.equal(await button.getAttribute('aria-expanded'), String(initial));
        assert.equal(await body.isVisible(), initial);
        assert.deepEqual(await totals(), before, 'Collapse changed totals');
      }
      const verifyResults = async () => {
        const meter = page.locator('#technical-meter');
        const actual = Math.round(Number(await meter.getAttribute('aria-valuenow')) / Number(await meter.getAttribute('aria-valuemax')) * 100);
        assert.equal(parseInt(await page.locator('#technical-percent').textContent()), actual);
        assert.equal(Number(await meter.getAttribute('aria-valuemin')), 0);
        assert((await meter.getAttribute('aria-valuetext')).startsWith(String(actual)));
        const shares = await page.locator('.department-share:not([hidden])').evaluateAll(rows => rows.map(row => ({
          value: Number(row.dataset.value), percent: parseInt(row.querySelector('[id^="share-percent-"]').textContent),
          fill: parseFloat(row.querySelector('.share-track > span').style.width),
        })));
        assert(Math.abs(shares.reduce((sum, row) => sum + row.percent, 0) - 100) <= 1);
        const sum = shares.reduce((total, row) => total + row.value, 0);
        shares.forEach((row, index) => {
          assert(index === 0 || row.value <= shares[index - 1].value, 'Share rows are not sorted');
          assert(Math.abs(row.fill - row.value / sum * 100) < 0.01, 'Share fill length is incorrect');
        });
      };
      await verifyResults();
      await page.locator('#value-f-cost-0').fill(await page.locator('#value-f-cost-0').getAttribute('max'));
      await verifyResults();
      const summary = await page.locator('#department-summary-0').textContent();
      assert(summary.includes(await page.locator('#row-money-0').textContent()));
      const beforeSwitch = await page.locator('#toggle-1').getAttribute('aria-expanded');
      await page.locator('#include-1').uncheck();
      assert.equal(await page.locator('#toggle-1').getAttribute('aria-expanded'), beforeSwitch);
      assert(await page.locator('#share-1').isHidden());
      await verifyResults();
      const rendering = await page.evaluate(() => {
        const luminance = color => {
          const channels = color.match(/[\d.]+/g).slice(0, 3).map(c => Number(c) / 255).map(c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
          return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
        };
        const fill = luminance(getComputedStyle(document.querySelector('.share-track > span')).backgroundColor);
        const panel = luminance(getComputedStyle(document.querySelector('.realistic')).backgroundColor);
        const walker = document.createTreeWalker(document.querySelector('.department-shares'), NodeFilter.SHOW_TEXT);
        let node, stray = false;
        while ((node = walker.nextNode())) if (node.parentElement.closest('.share-caption') && node.textContent.trim() === ':') stray = true;
        return { contrast: (Math.max(fill, panel) + 0.05) / (Math.min(fill, panel) + 0.05), stray };
      });
      assert(rendering.contrast >= 3, 'Value fill contrast below 3:1');
      assert(!rendering.stray, 'Stray colon in share caption');
      console.log(`PASS: ${lang}, ${width} px: segments, independent cards, unchanged collapse totals, meter, sorted shares and bar contrast.`);
    }
  }
});
