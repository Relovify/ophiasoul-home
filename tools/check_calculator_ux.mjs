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
      await page.waitForFunction(() => !document.getElementById('f-people-0').disabled);
      await page.evaluate(() => document.fonts.ready);
      const totals = () => page.locator('#calculator-results [data-exact]').evaluateAll(items => items.map(item => item.dataset.exact));
      const circles = { micro: 24, small: 32, mid: 44, enterprise: 56 };
      for (const segment of ['micro', 'small', 'mid', 'enterprise']) {
        await page.locator(`label[for="segment-${segment}"]`).click();
        assert(await page.locator('#segment-' + segment).isChecked(), `${mode} ${lang} ${width}: ${segment} not chosen`);
        for (const card of await page.locator('.size-card').all()) {
          const key = await card.getAttribute('data-size');
          const chosen = key === segment;
          const state = await card.evaluate(el => {
            const style = getComputedStyle(el), circle = el.querySelector('.size-circle').getBoundingClientRect();
            const guide = getComputedStyle(document.documentElement).getPropertyValue('--guide').trim();
            const probe = document.createElement('i'); probe.style.color = guide; document.body.append(probe);
            const blue = getComputedStyle(probe).color; probe.remove();
            const box = el.getBoundingClientRect();
            const words = [...el.querySelectorAll('.size-name, .size-detail')].every(part => {
              const node = part.firstChild;
              return [...node.textContent.matchAll(/\S+/gu)].every(word => {
                const range = document.createRange();
                range.setStart(node, word.index); range.setEnd(node, word.index + word[0].length);
                const rects = [...range.getClientRects()];
                return rects.length > 0 && rects.every(rect => Math.abs(rect.top - rects[0].top) < 0.5 &&
                  rect.left >= box.left && rect.right <= box.right + 0.5);
              });
            });
            return { chosenClass: el.classList.contains('is-chosen'), border: parseFloat(style.borderTopWidth), borderColor: style.borderTopColor, blue,
              check: Number(getComputedStyle(el.querySelector('.size-check')).opacity), circle: [circle.width, circle.height],
              width: box.width, height: box.height, words,
              fonts: [...el.querySelectorAll('.size-name, .size-detail')].map(part => parseFloat(getComputedStyle(part).fontSize)) };
          });
          assert.equal(state.chosenClass, chosen);
          assert.equal(state.border, chosen ? 3 : 1, `${mode} ${lang} ${width}: ${key} border width`);
          if (chosen) assert.equal(state.borderColor, state.blue, `${mode} ${lang} ${width}: chosen border is not the guide blue`);
          assert.equal(state.check, chosen ? 1 : 0, `${mode} ${lang} ${width}: ${key} check mark`);
          // The circle grows with the category and never with the choice.
          assert.deepEqual(state.circle, [circles[key], circles[key]], `${mode} ${lang} ${width}: ${key} circle size`);
          assert(state.width >= 44 && state.height >= 44, 'Size card hit area below 44 px');
          assert(state.words, `${mode} ${lang} ${width} ${key}: a word splits across lines or leaves its card`);
          assert(state.fonts.every(size => size >= 14), `${mode} ${lang} ${width} ${key}: card text below 14 px`);
        }
      }
      await page.locator('label[for="segment-mid"]').click();
      assert.equal(await page.locator('.department-card[open]').count(), 0, 'Departments start closed');
      const before = await totals();
      const summaries = await page.locator('.department-card > summary').all();
      for (const [index, summary] of summaries.entries()) {
        await summary.focus();
        await page.keyboard.press('Enter');
        assert.equal(await page.locator('.department-card[open]').count(), index + 1, 'Several departments can be open');
        assert(await page.locator('#department-body-' + index).isVisible());
        assert.deepEqual(await totals(), before, 'Opening a department changed the estimate');
      }
      for (const summary of summaries) {
        await summary.focus();
        await page.keyboard.press('Space');
      }
      assert.equal(await page.locator('.department-card[open]').count(), 0);
      assert.deepEqual(await totals(), before, 'Closing a department changed the estimate');
      await summaries[0].click();
      await summaries[1].click();
      const verifyResults = async () => {
        const result = await page.evaluate(() => ({
          value: document.getElementById('r-savedValue').textContent, exact: Number(document.getElementById('r-savedValue').dataset.exact),
          annual: Number(document.getElementById('r-annualValue').dataset.exact),
        }));
        assert.equal(result.value, '$' + result.exact.toLocaleString('en-US'), 'Displayed amount does not follow the one rounding rule');
        const shares = await page.locator('.department-share:not([hidden])').evaluateAll(rows => rows.map(row => ({
          value: Number(row.dataset.value), text: row.querySelector('.share-value').textContent,
          fill: parseFloat(row.querySelector('.share-track > span').style.width),
          height: row.querySelector('.share-track').getBoundingClientRect().height,
        })));
        const sum = shares.reduce((total, row) => total + row.value, 0);
        assert(Math.abs(sum - result.exact) <= shares.length, 'Bars do not add up to the monthly estimate');
        shares.forEach((row, index) => {
          assert(index === 0 || row.value <= shares[index - 1].value, 'Bars are not ranked');
          assert.equal(row.text, '$' + row.value.toLocaleString('en-US'), 'A bar lacks its dollar value');
          assert(Math.abs(row.fill - row.value / sum * 100) < 0.05, 'Bar length is incorrect');
          assert.equal(row.height, 8, 'Bars are 8 px high');
        });
      };
      await verifyResults();
      const cost = page.locator('#f-cost-0');
      await cost.fill(await cost.getAttribute('max'));
      await verifyResults();
      assert.equal(await page.locator('#summary-money-0').textContent(), await page.locator('#row-money-0').textContent());
      const draft = await totals();
      await cost.fill('');
      assert(await page.locator('#error-f-cost-0').isVisible(), 'An empty field shows no inline error');
      assert.deepEqual(await totals(), draft, 'An invalid edit changed the last valid estimate');
      await cost.fill(await cost.getAttribute('max'));
      assert(await page.locator('#error-f-cost-0').isHidden());
      const openBefore = await page.locator('#department-1').evaluate(el => el.open);
      await page.locator('#include-1').uncheck();
      assert.equal(await page.locator('#department-1').evaluate(el => el.open), openBefore, 'Excluding changed the fold');
      assert(await page.locator('#share-1').isHidden());
      await verifyResults();
      const rendering = await page.evaluate(() => {
        const luminance = color => {
          const channels = color.match(/[\d.]+/g).slice(0, 3).map(c => Number(c) / 255).map(c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
          return channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
        };
        const ratio = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
        const ground = element => {
          for (let node = element; node; node = node.parentElement) {
            const color = getComputedStyle(node).backgroundColor;
            if (!/rgba\([^)]*,\s*0\)|transparent/.test(color)) return color;
          }
          return 'rgb(255, 255, 255)';
        };
        const bar = document.querySelector('.share-track > span');
        const fill = luminance(getComputedStyle(bar).backgroundColor);
        const name = document.querySelector('.share-name');
        return { track: ratio(fill, luminance(getComputedStyle(bar.parentElement).backgroundColor)),
          page: ratio(fill, luminance(ground(bar.parentElement.parentElement))),
          name: ratio(luminance(getComputedStyle(name).color), luminance(ground(name))) };
      });
      assert(rendering.track >= 3 && rendering.page >= 3, 'Bar fill contrast below 3:1');
      assert(rendering.name >= 4.5, 'Department name contrast below 4.5:1');
      console.log(`PASS: ${mode}, ${lang}, ${width} px: size cards, independent folds, unchanged totals on open, inline errors, ranked 8 px bars and contrast.`);
    }
  }
}, { isMobile: mode === 'touch', hasTouch: mode === 'touch' });
}
