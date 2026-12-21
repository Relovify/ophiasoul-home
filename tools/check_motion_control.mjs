// Run with the same PLAYWRIGHT_CORE and CHROMIUM_PATH as check_flow_labels.mjs.
// The page-wide «Pausar movimiento» / "Pause motion" control lives in the footer and nowhere else.
// On every built page: exactly one control, as the line right after the footer links, when something other than a
// logo strip moves by itself (the hero, the connectors, the flow line, the closing gears, the request art), and none
// when only the logo strip moves (the strip carries its own pause at its corner). No section ever holds one. Then,
// in both languages: its name, the pause it applies to every loop, the state kept for the visit, keyboard use,
// a 44 px target that fits on one line at 320, 393, 768, 1024 and 1280 px, and hidden under reduced motion.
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
assert.equal(new Set(built).size, built.length);
assert(built.includes('index.html') && built.includes('en/request.html') && built.length >= 40, 'page discovery');
const words = { es: ['Pausar movimiento', 'Reanudar movimiento'], en: ['Pause motion', 'Resume motion'] };

function placement() {
  const controls = [...document.querySelectorAll('.motion-control, .motion-toggle')];
  const toggles = [...document.querySelectorAll('.motion-toggle')];
  const foot = document.querySelector('footer.foot');
  const outsideFoot = controls.filter(node => !foot || !foot.contains(node)).length;
  const inSection = controls.filter(node => node.closest('main, section, .slide, article')).length;
  const toggle = toggles[0];
  const row = toggle && toggle.parentElement;
  const links = foot && foot.querySelector('.foot-links');
  // anything that loops by itself outside the logo strips, by its running animations, and the hero's canvas rays
  const loops = document.getAnimations().filter(animation => {
    const target = animation.effect && animation.effect.target;
    const timing = animation.effect && animation.effect.getComputedTiming();
    return target && timing && timing.iterations === Infinity && !target.closest('.logo-strip');
  }).length + document.querySelectorAll('canvas.hero-rays').length;
  return {
    lang: document.documentElement.lang,
    moving: !!document.querySelector('.slide.cover.layered, .home-phases, .offer-flow, .travel-steps, .slide.close.layered, .intake-art'),
    loops, toggles: toggles.length, controls: controls.length, outsideFoot, inSection,
    afterLinks: !!(row && row.classList.contains('motion-control') && (links ? row.previousElementSibling === links : row.parentElement === foot.querySelector('.wrap'))),
    type: toggle && toggle.getAttribute('type'), tag: toggle && toggle.tagName,
    name: toggle && toggle.textContent.trim(), iconHidden: toggle && toggle.querySelector('svg').getAttribute('aria-hidden'),
  };
}

await withBrowser(async ({ context, base }) => {
  const page = await context.newPage();
  let withControl = 0;
  for (const path of built) {
    await page.setViewportSize({ width: 1280, height: 900 });
    await page.goto(base + '/' + path, { waitUntil: 'load' });
    await page.waitForTimeout(150);
    const p = await page.evaluate(placement);
    const lang = p.lang.startsWith('en') ? 'en' : 'es';
    assert.equal(p.outsideFoot, 0, `${path}: a motion control outside the footer`);
    assert.equal(p.inSection, 0, `${path}: a motion control inside a section`);
    if (p.moving) {
      withControl++;
      assert.equal(p.toggles, 1, `${path}: needs exactly one footer motion control`);
      assert.equal(p.controls, 2, `${path}: one row, one button`);
      assert(p.afterLinks, `${path}: the control must be the line right after the footer links`);
      assert.equal(p.tag, 'BUTTON'); assert.equal(p.type, 'button');
      assert.equal(p.name, words[lang][0], `${path}: accessible name`);
      assert.equal(p.iconHidden, 'true', `${path}: the icon is decoration`);
    } else {
      assert.equal(p.toggles + p.controls, 0, `${path}: no motion control where only the logo strip moves`);
      assert.equal(p.loops, 0, `${path}: something outside the logo strip loops without a pause control`);
    }
  }
  assert(withControl >= 20, `only ${withControl} pages carry the control`);
  console.log(`PASS placement on ${built.length} pages: ${withControl} with one footer control, the rest with only a logo strip and its own pause`);

  for (const path of ['index.html', 'en/index.html', 'caio.html', 'en/caio.html', 'solicitud.html', 'en/request.html', 'aviso-de-privacidad.html', 'en/about.html']) {
    const lang = path.startsWith('en/') ? 'en' : 'es';
    await page.goto(base + '/' + path, { waitUntil: 'load' });
    await page.evaluate(() => window.sessionStorage.clear());
    await page.reload({ waitUntil: 'load' });
    const toggle = page.locator('footer.foot .motion-toggle');
    await toggle.scrollIntoViewIfNeeded();
    assert.equal((await toggle.textContent()).trim(), words[lang][0]);
    await toggle.click();
    await page.waitForTimeout(100);
    const paused = await page.evaluate(() => ({
      root: document.documentElement.classList.contains('motion-paused'),
      stored: window.sessionStorage.getItem('ophiasoul-motion'),
      held: [...document.querySelectorAll('.slide.cover.layered, .logo-strip, .home-phases, .offer-flow, .travel-steps, .slide.close.layered')].every(el => el.classList.contains('ambient-hold')),
      art: [...document.querySelectorAll('.intake-art')].every(el => el.classList.contains('art-paused')),
      logos: [...document.querySelectorAll('.logo-scroll')].every(el => getComputedStyle(el).animationPlayState === 'paused'),
      running: document.getAnimations().filter(animation => animation.playState === 'running'
        && animation.effect && animation.effect.getComputedTiming().iterations === Infinity).length,
    }));
    assert.deepEqual(paused, { root: true, stored: 'paused', held: true, art: true, logos: true, running: 0 }, `${path}: pause`);
    assert.equal((await toggle.textContent()).trim(), words[lang][1]);
    await page.reload({ waitUntil: 'load' });
    assert(await page.evaluate(() => document.documentElement.classList.contains('motion-paused')), `${path}: the pause lasts the visit`);
    assert.equal((await toggle.textContent()).trim(), words[lang][1]);
    await toggle.focus();
    await page.keyboard.press('Enter');
    assert(!(await page.evaluate(() => document.documentElement.classList.contains('motion-paused'))), `${path}: Enter resumes`);
    assert.equal(await page.evaluate(() => window.sessionStorage.getItem('ophiasoul-motion')), 'running');
    await page.keyboard.press('Space');
    assert(await page.evaluate(() => document.documentElement.classList.contains('motion-paused')), `${path}: Space pauses`);
    await page.keyboard.press('Space');
    for (const width of [320, 393, 768, 1024, 1280]) {
      await page.setViewportSize({ width, height: 800 });
      await toggle.scrollIntoViewIfNeeded();
      const box = await toggle.evaluate(button => {
        const r = button.getBoundingClientRect();
        const label = button.querySelector('span');
        const range = document.createRange(); range.selectNodeContents(label);
        return { w: r.width, h: r.height, left: r.left, right: r.right, lines: new Set([...range.getClientRects()].map(rect => Math.round(rect.top))).size,
          overflow: document.documentElement.scrollWidth > window.innerWidth };
      });
      assert(box.w >= 44 && box.h >= 44, `${path} ${width}: target ${box.w}x${box.h}`);
      assert(box.left >= 16 && box.right <= width - 16, `${path} ${width}: outside the gutter`);
      assert.equal(box.lines, 1, `${path} ${width}: the label wraps`);
      assert(!box.overflow, `${path} ${width}: horizontal scroll`);
    }
  }
  console.log('PASS name, pause of every loop, state kept on reload, Enter and Space, 44 px on one line at 320-1280 in both languages');
}, { reducedMotion: 'no-preference' });

await withBrowser(async ({ context, base }) => {
  const page = await context.newPage();
  for (const path of ['index.html', 'en/caio.html']) {
    await page.goto(base + '/' + path, { waitUntil: 'load' });
    assert(!(await page.locator('footer.foot .motion-toggle').isVisible()), `${path}: shown under reduced motion`);
  }
  console.log('PASS hidden under reduced motion');
});
