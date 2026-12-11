// Run with the same PLAYWRIGHT_CORE and CHROMIUM_PATH as check_flow_labels.mjs.
// The shared browser harness blocks outside requests before they connect.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { withBrowser, root } from './check_flow_labels.mjs';

const standalone = readFileSync(join(root, 'build.py'), 'utf8').match(/STANDALONE_HTML = \(([^)]+)\)/)[1];
const built = [...standalone.matchAll(/"([^"]+)"/g)].map(match => match[1]);
for (const directory of ['content', 'content/en']) {
  for (const file of readdirSync(join(root, directory)).filter(file => file.endsWith('.md'))) {
    const output = readFileSync(join(root, directory, file), 'utf8').match(/^output: (.+)$/m)?.[1];
    if (output) built.push(...['', 'preview/light/', 'preview/dark/', 'preview/mix/'].map(prefix => prefix + output));
  }
}
const pages = built.filter(path => /class="logo-strip"/.test(readFileSync(join(root, path), 'utf8')));
assert(pages.includes('condiciones.html') && pages.includes('en/conditions.html'));
assert.equal(new Set(pages).size, pages.length);
console.log(`Discovered ${pages.length} built pages with carousels.`);

await withBrowser(async ({ context, base }) => {
  const page = await context.newPage();
  async function running(index) {
    await page.waitForFunction(index => {
      const strip = document.querySelectorAll('.logo-strip')[index];
      const row = strip.querySelector('.logo-scroll');
      const style = getComputedStyle(row);
      return style.animationName === 'logo-drift' && style.animationPlayState === 'running'
        && row.getAnimations().some(animation => animation.playState === 'running');
    }, index, { timeout: 2000 });
  }
  for (const width of [375, 1440]) {
    await page.setViewportSize({ width, height: 900 });
    for (const path of pages) {
      await page.emulateMedia({ reducedMotion: 'no-preference' });
      await page.goto(base + '/' + path);
      const strips = page.locator('.logo-strip');
      const count = await strips.count();
      assert(count > 0, path);
      for (let index = 0; index < count; index++) {
        const strip = strips.nth(index);
        await strip.evaluate(node => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
        await running(index);
        const time = await strip.locator('.logo-scroll').evaluate(node => node.getAnimations()[0].currentTime);
        // A just-started animation can still hold its start time for a frame or two, so give it
        // up to one second to move past the sampled time; a stalled loop still fails here.
        await page.waitForFunction(([index, start]) => {
          const row = document.querySelectorAll('.logo-strip')[index].querySelector('.logo-scroll');
          return row.getAnimations()[0].currentTime > start;
        }, [index, time], { timeout: 1000 }).catch(() => assert.fail(`${path} ${width}: animation time did not advance`));
        const toggle = strip.locator('.logo-toggle');
        assert(await toggle.isVisible(), `${path} ${width}: missing pause button`);
        await toggle.evaluate(node => node.click());
        assert.equal(await toggle.getAttribute('aria-pressed'), 'true');
        assert.equal(await strip.locator('.logo-scroll').evaluate(node => getComputedStyle(node).animationPlayState), 'paused');
        await toggle.evaluate(node => node.click());
        await running(index);
        await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
        await strip.evaluate(node => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
        await running(index);
      }
      await page.emulateMedia({ reducedMotion: 'reduce' });
      for (let index = 0; index < count; index++) {
        const strip = strips.nth(index);
        await strip.evaluate(node => node.scrollIntoView({ block: 'center', behavior: 'instant' }));
        assert.equal(await strip.locator('.logo-scroll').evaluate(node => getComputedStyle(node).animationName), 'none');
      }
      console.log(`PASS ${path} ${width}: ${count} carousel(s), autoplay within 2 s, advancing time, pause, re-entry, reduced motion`);
    }
  }
}, { reducedMotion: 'no-preference' });
