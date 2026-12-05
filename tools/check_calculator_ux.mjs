import assert from 'node:assert/strict';
import { withBrowser, interceptLead } from './check_flow_labels.mjs';

for (const mode of ['desktop', 'touch']) {
await withBrowser(async ({ context, base }) => {
  const page = await context.newPage();
  await interceptLead(page);
  for (const filename of ['caio.html', 'en/caio.html']) {
    for (const width of [320, 768, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(`${base}/${filename}`);
      const panels = await page.locator('.estimate.realistic').evaluateAll(items => {
        const luminance = color => {
          const channels = color.match(/[\d.]+/g).slice(0, 3).map(c => Number(c) / 255)
            .map(c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
          return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
        };
        return items.map(panel => {
          const ink = getComputedStyle(panel.querySelector('h3')).color;
          const ground = getComputedStyle(panel).backgroundColor;
          const light = Math.max(luminance(ink), luminance(ground));
          const dark = Math.min(luminance(ink), luminance(ground));
          return { variant: panel.classList.contains('estimate-ivory') ? 'ivory' : 'teal',
            ink, ground, contrast: (light + 0.05) / (dark + 0.05) };
        });
      });
      assert.equal(panels.length, 1, `${filename}: missing realistic panel`);
      for (const panel of panels) {
        assert.equal(panel.variant, 'ivory', `${filename}: realistic panel must use ivory`);
        assert(panel.contrast >= 4.5,
          `${mode} ${filename} ${width} px ${panel.variant}: h3 ${panel.ink} on ${panel.ground} = ${panel.contrast}:1, below 4.5:1`);
      }
      console.log(`PASS: ${mode}, ${filename}, ${width} px: realistic h3 contrast >= 4.5:1 for ${panels.map(panel => panel.variant).join(', ')}.`);
    }
  }
  for (const lang of ['es', 'en']) {
    for (const width of [320, 375, 600, 700, 767, 768, 1280]) {
      await page.setViewportSize({ width, height: 900 });
      await page.goto(`${base}/${lang === 'en' ? 'en/' : ''}caio.html`);
      await page.waitForFunction(() => !document.querySelector('.slider').disabled);
      await page.evaluate(() => document.fonts.ready);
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
          if (chosen) {
            const padded = await button.evaluate(face => {
              const ring = face.querySelector('.company-circle').getBoundingClientRect();
              const card = face.closest('.calc');
              const box = card.getBoundingClientRect();
              const style = getComputedStyle(card);
              return ring.left >= box.left + parseFloat(style.borderLeftWidth) + parseFloat(style.paddingLeft) + 4 &&
                ring.right <= box.right - parseFloat(style.borderRightWidth) - parseFloat(style.paddingRight) - 4 &&
                ring.top >= box.top + parseFloat(style.borderTopWidth) + parseFloat(style.paddingTop) + 4 &&
                ring.bottom <= box.bottom - parseFloat(style.borderBottomWidth) - parseFloat(style.paddingBottom) - 4;
            });
            assert(padded, `${mode} ${lang} ${width} ${segment}: chosen circle lacks 4 px of card padding`);
          }
          const text = await button.evaluate(face => {
            const circle = face.querySelector('.company-circle');
            const ring = circle.getBoundingClientRect();
            const border = Math.max(...['Top', 'Right', 'Bottom', 'Left'].map(side => parseFloat(getComputedStyle(circle)['border' + side + 'Width'])));
            const cx = (ring.left + ring.right) / 2, cy = (ring.top + ring.bottom) / 2;
            const radius = Math.min(ring.width, ring.height) / 2 - border - 3;
            const chosen = face.classList.contains('is-chosen');
            const phone = matchMedia('(width < 768px)').matches;
            const walker = document.createTreeWalker(face, NodeFilter.SHOW_TEXT);
            const results = [];
            let node;
            while ((node = walker.nextNode())) {
              if (!node.textContent.trim()) continue;
              const style = getComputedStyle(node.parentElement);
              const range = document.createRange();
              range.selectNodeContents(node);
              // The phone boundary tokens are visually clipped.
              const tokens = node.parentElement.closest('.company-tokens');
              const clipped = tokens && getComputedStyle(tokens).clipPath === 'inset(50%)';
              const label = node.parentElement.closest('b');
              const wholeWords = !label || [...node.textContent.matchAll(/\S+/gu)].every(word => {
                const wordRange = document.createRange();
                wordRange.setStart(node, word.index);
                wordRange.setEnd(node, word.index + word[0].length);
                const rects = [...wordRange.getClientRects()];
                return rects.length > 0 && rects.every(rect => Math.abs(rect.top - rects[0].top) < 0.5);
              });
              results.push({
                label: node.textContent.trim(), fontSize: parseFloat(style.fontSize), wholeWords,
                fits: clipped || [...range.getClientRects()].every(rect => chosen && phone && label ?
                  rect.top >= ring.bottom : chosen ?
                  [[rect.left, rect.top], [rect.right, rect.top], [rect.left, rect.bottom], [rect.right, rect.bottom]]
                    .every(([x, y]) => Math.hypot(x - cx, y - cy) <= radius) :
                  (rect.left >= ring.left - 0.5 && rect.right <= ring.right + 0.5 && rect.top >= ring.top - 0.5 && rect.bottom <= ring.bottom + 0.5) ||
                  rect.top >= ring.bottom),
              });
            }
            return results;
          });
          assert(text.length > 0, 'Segment text is missing');
          for (const node of text) {
            assert(node.fontSize >= 11, `${mode} ${lang} ${width} ${segment}: ${node.label} font below 11 px`);
            assert(node.wholeWords, `${mode} ${lang} ${width} ${segment}: ${node.label} splits a word across lines`);
            assert(node.fits, `${mode} ${lang} ${width} ${segment}: ${node.label} crosses the ring`);
          }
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
      console.log(`PASS: ${mode}, ${lang}, ${width} px: segments, independent cards, unchanged collapse totals, meter, sorted shares and bar contrast.`);
    }
  }
}, { isMobile: mode === 'touch', hasTouch: mode === 'touch' });
}
