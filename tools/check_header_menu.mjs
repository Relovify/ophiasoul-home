// The header menu: five links, one row whenever the row fits, else the «Menú» disclosure.
// Run with the same PLAYWRIGHT_CORE and CHROMIUM_PATH as check_flow_labels.mjs.
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join, posix } from 'node:path';
import { root, withBrowser } from './check_flow_labels.mjs';

const MENU = {
  es: ['caio', 'explicacion-consultoria', 'caio#calculator', 'lista-de-verificacion', 'quien-esta-detras'],
  en: ['en/caio', 'en/how-we-work', 'en/caio#calculator', 'en/ai-vendor-checklist', 'en/about'],
};
const LABELS = {
  es: ['Dirección de IA', 'Cómo trabajamos', 'Calculadora de tiempo', 'Lista de verificación', 'Quién está detrás'],
  en: ['AI leadership', 'How we work', 'Time Calculator', 'Vendor checklist', 'About'],
};
const LISTED = { '': 'brand', 'en': 'brand', caio: 0, 'en/caio': 0, 'explicacion-consultoria': 1, 'en/how-we-work': 1,
  'lista-de-verificacion': 3, 'en/ai-vendor-checklist': 3, 'quien-esta-detras': 4, 'en/about': 4 };
const UNLISTED = ['condiciones', 'aviso-de-privacidad', 'en/conditions', 'en/privacy-notice', 'solicitud', 'en/request'];
const FORBIDDEN = /(?:^|\/)(?:condiciones|aviso-de-privacidad|conditions|privacy-notice|solicitud|request|cuestionario-[\w-]+|questionnaire-[\w-]+|404)(?:\.html)?(?:#|$)/;
const PAGES = [...Object.keys(LISTED), ...UNLISTED];
const WIDTHS = [320, 360, 375, 393, 402, 480, 540, 1024, 1280, 1440];
const file = key => join(root, (key === '' ? 'index' : key === 'en' ? 'en/index' : key) + '.html');
const failures = [];
function check(name, fn) {
  try { fn(); console.log('ok   ' + name); } catch (error) { failures.push(name); console.error('FAIL ' + name + ': ' + error.message); }
}
async function checkAsync(name, fn) {
  try { await fn(); console.log('ok   ' + name); } catch (error) { failures.push(name); console.error('FAIL ' + name + ': ' + error.message); }
}
function header(source) { return source.match(/<header class="bar"[^>]*>([\s\S]*?)<\/header>/)[1]; }
function menuLinks(source) {
  const nav = header(source).match(/<nav class="menu-nav"[^>]*>([\s\S]*?)<\/nav>/)[1];
  return [...nav.matchAll(/<a href="([^"]*)"([^>]*)>([^<]*)<\/a>/g)].map(m => ({ href: m[1], attrs: m[2], text: m[3] }));
}
// a link written in a page of `key` → the page key and fragment it points at, on the published (extensionless) site
function resolveLink(key, href) {
  const [path, fragment = ''] = href.split('#');
  const dir = key.includes('/') ? posix.dirname(key) : key === 'en' ? 'en' : '';
  if (path === '') return { key, fragment };
  let target = posix.normalize(posix.join(dir || '.', path)).replace(/\/$/, '');
  if (target === '.' || target === 'index') target = '';
  if (target.endsWith('/index')) target = target.slice(0, -6);
  return { key: target, fragment };
}

// ── the built pages ──
for (const key of PAGES) {
  const source = readFileSync(file(key), 'utf8');
  const lang = key === 'en' || key.startsWith('en/') ? 'en' : 'es';
  check(`${key || 'index'}: five links in the agreed order, each resolving, fragments included`, () => {
    const links = menuLinks(source);
    assert.deepEqual(links.map(l => l.text), LABELS[lang]);
    const targets = links.map(l => resolveLink(key, l.href));
    assert.deepEqual(targets.map(t => t.key + (t.fragment ? '#' + t.fragment : '')), MENU[lang]);
    for (const t of targets) {
      assert(existsSync(file(t.key)), t.key);
      if (t.fragment) assert(readFileSync(file(t.key), 'utf8').includes(`id="${t.fragment}"`), t.key + '#' + t.fragment);
    }
    for (const l of links) assert(!FORBIDDEN.test(l.href), l.href);
  });
  check(`${key || 'index'}: aria-current marks exactly the current destination, never a language or the calculator`, () => {
    const head = header(source);
    const marked = [...head.matchAll(/<a\b[^>]*aria-current="page"[^>]*>/g)].map(m => m[0]);
    const links = menuLinks(source);
    if (key in LISTED) {
      assert.equal(marked.length, 1, marked.join(' | '));
      if (LISTED[key] === 'brand') assert.match(marked[0], /class="wordmark"/);
      else assert.equal(links.findIndex(l => l.attrs.includes('aria-current')), LISTED[key]);
    } else assert.equal(marked.length, 0, marked.join(' | '));
    assert(!/class="lang-(?:on|to)"[^>]*aria-current/.test(head));
    assert(!links[2].attrs.includes('aria-current'));
  });
  check(`${key || 'index'}: landmarks, names and the native disclosure`, () => {
    const head = header(source);
    const n = lang === 'es'
      ? ['Ophiasoul, inicio', 'Navegación principal', 'Menú principal', 'Idioma', 'Español, idioma actual', 'Inglés, cambiar idioma', '>Menú<']
      : ['Ophiasoul, home', 'Main navigation', 'Main menu', 'Language', 'English, current language', 'Spanish, change language', '>Menu<'];
    for (const name of n) assert(head.includes(name), name);
    assert.equal((head.match(/<details\b/g) || []).length, 1);
    assert.equal((head.match(/<nav\b/g) || []).length, 2);
    assert(!/role="(?:menu|menuitem|dialog)"|aria-expanded/.test(head));
    assert.match(head, /<a class="lang-on"[^>]*hreflang="es|<a class="lang-on"[^>]*hreflang="en/);
    assert.match(head, /class="flag"[\s\S]*?class="lang-code" aria-hidden="true">(?:ES|EN)</);
  });
}
check('English and Spanish menus point at twin pages, in the same order', () => {
  const twin = key => resolveLink(key, header(readFileSync(file(key), 'utf8')).match(/class="lang-to" href="([^"]*)"/)[1]).key;
  MENU.es.forEach((target, i) => {
    const [es] = target.split('#'), [en] = MENU.en[i].split('#');
    assert.equal(twin(es), en, target);
    assert.equal(target.split('#')[1], MENU.en[i].split('#')[1]);
  });
});

// ── in the browser ──
const layout = () => {
  const bar = document.querySelector('header.bar'), row = bar.querySelector('.bar-row');
  const visible = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden'; };
  const controls = [...bar.querySelectorAll('a, summary')].filter(visible);
  const small = controls.filter(el => { const r = el.getBoundingClientRect(); return r.width < 44 - 0.5 || r.height < 44 - 0.5; })
    .map(el => (el.textContent.trim() || el.getAttribute('aria-label')) + ' ' + Math.round(el.getBoundingClientRect().width) + 'x' + Math.round(el.getBoundingClientRect().height));
  // the words of each control stay inside it (the season's flower is decoration and may stand out)
  const clipped = controls.filter(el => {
    const box = el.getBoundingClientRect(), range = document.createRange(), walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
      const text = walker.currentNode;
      if (!text.textContent.trim() || text.parentElement.getBoundingClientRect().width <= 2) continue;
      range.selectNodeContents(text);
      for (const r of range.getClientRects()) if (r.width && (r.left < box.left - 0.5 || r.right > box.right + 0.5 || r.top < box.top - 0.5 || r.bottom > box.bottom + 0.5)) return true;
    }
    return false;
  }).map(el => el.textContent.trim());
  const frameBox = document.querySelector('.frame').getBoundingClientRect();
  const outside = controls.filter(el => { const r = el.getBoundingClientRect(); return r.left < Math.max(0, frameBox.left) - 0.5 || r.right > Math.min(innerWidth, frameBox.right) + 0.5; })
    .map(el => el.textContent.trim() || el.className);
  const kids = [...row.children].filter(visible).map(el => el.getBoundingClientRect());
  let overlap = false;
  for (let i = 1; i < kids.length; i++) if (kids[i].left < kids[i - 1].right - 0.5) overlap = true;
  const labels = [...bar.querySelectorAll('.menu-nav a, summary span, .cta-head > span, .lang-code')].filter(visible);
  const wrapped = labels.filter(el => el.closest('[data-wide]') || el.closest('summary') || el.closest('.cta-head'))
    .filter(el => { const range = document.createRange(); range.selectNodeContents(el);
      return new Set([...range.getClientRects()].filter(r => r.width > 0).map(r => Math.round(r.top))).size > 1; }).map(el => el.textContent);
  const frame = document.querySelector('.frame').getBoundingClientRect();
  const panel = bar.querySelector('.menu-panel');
  const panelOut = visible(panel) && (panel.getBoundingClientRect().left < frame.left - 0.5 || panel.getBoundingClientRect().right > frame.right + 0.5);
  return { wide: bar.hasAttribute('data-wide'), overflow: document.documentElement.scrollWidth > innerWidth, small, clipped, outside, overlap, wrapped, panelOut,
    calc: visible(bar.querySelector('.bar-calc')), word: visible(bar.querySelector('.wordmark-text')) && bar.querySelector('.wordmark-text').getBoundingClientRect().width > 2 };
};

await withBrowser(async ({ context, base }) => {
  const page = await context.newPage();
  for (const key of PAGES) {
    for (const width of WIDTHS) {
      await checkAsync(`${key || 'index'} at ${width}px: no overflow, clipping, overlap or target under 44 px, closed and open`, async () => {
        await page.setViewportSize({ width, height: 800 });
        await page.goto(base + '/' + (key === '' ? '' : key === 'en' ? 'en/' : key));
        await page.evaluate(() => document.fonts.ready);
        await page.waitForTimeout(30);
        for (const open of [false, true]) {
          if (open) await page.evaluate(() => { const m = document.querySelector('details.menu'); if (!document.querySelector('header.bar[data-wide]')) m.open = true; });
          const l = await page.evaluate(layout);
          const state = open ? 'open' : 'closed';
          assert(!l.overflow, state + ': page scrolls sideways');
          assert.deepEqual(l.small, [], state + ': small targets');
          assert.deepEqual(l.clipped, [], state + ': clipped');
          assert.deepEqual(l.outside, [], state + ': outside the screen');
          assert(!l.overlap, state + ': overlapping controls');
          assert.deepEqual(l.wrapped, [], state + ': a one-line label wraps');
          assert(!l.panelOut, state + ': the panel leaves the frame');
          assert.equal(l.calc, !l.wide && width >= 360, 'the calculator icon shows beside «Menú» from 360 px, never in the row');
          if (width < 480) assert(!l.word, 'mark only under 480 px');
          if (width >= 540) assert(l.word, 'the name shows once the folded bar holds it (540 px)');
          if (width <= 480) assert(!l.wide, 'a phone shows «Menú»');
        }
      });
    }
  }
  await checkAsync('the row shows at 1440 px in both languages and folds on a phone', async () => {
    for (const key of ['caio', 'en/caio']) {
      await page.setViewportSize({ width: 1440, height: 900 }); await page.goto(base + '/' + key);
      await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(50);
      assert(await page.evaluate(() => document.querySelector('header.bar').hasAttribute('data-wide')), key);
      await page.setViewportSize({ width: 393, height: 900 }); await page.waitForTimeout(80);
      assert(!(await page.evaluate(() => document.querySelector('header.bar').hasAttribute('data-wide'))), key);
    }
  });
  await checkAsync('Escape closes the panel and returns focus; closed links are never tabbable; Tab can leave', async () => {
    await page.setViewportSize({ width: 375, height: 800 }); await page.goto(base + '/caio');
    await page.evaluate(() => document.fonts.ready);
    await page.focus('header .wordmark');
    const order = [];
    for (let i = 0; i < 4; i++) { await page.keyboard.press('Tab'); order.push(await page.evaluate(() => { const a = document.activeElement; return a.closest('.menu-nav') ? 'LINK' : a.className || a.tagName; })); }
    assert.deepEqual(order.slice(0, 3), ['bar-calc', 'SUMMARY', 'cta cta-head has-short'], order.join(','));
    await page.focus('header summary'); await page.keyboard.press('Enter');
    assert(await page.evaluate(() => document.querySelector('details.menu').open));
    assert.equal(await page.evaluate(() => document.activeElement.tagName), 'SUMMARY');
    await page.keyboard.press('Tab');
    assert(await page.evaluate(() => !!document.activeElement.closest('.menu-nav')));
    await page.keyboard.press('Escape');
    assert(!(await page.evaluate(() => document.querySelector('details.menu').open)));
    assert.equal(await page.evaluate(() => document.activeElement.tagName), 'SUMMARY');
    await page.keyboard.press('Enter');
    for (let i = 0; i < 8; i++) await page.keyboard.press('Tab');   // five links, ES, EN, then the call to action
    assert.match(await page.evaluate(() => document.activeElement.className), /cta-head/);
    assert(!(await page.evaluate(() => document.querySelector('details.menu').open)), 'focus leaving closes the panel');
    await page.click('header summary');
    await page.mouse.click(200, 700);
    assert(!(await page.evaluate(() => document.querySelector('details.menu').open)), 'a press outside closes the panel');
  });
  await checkAsync('same-page anchors land below the header and focus their heading', async () => {
    for (const [width, open] of [[375, true], [1440, false]]) {
      await page.setViewportSize({ width, height: 800 }); await page.goto(base + '/caio');
      await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(50);
      if (open) await page.click('header summary');
      await page.click('header .menu-nav a[href="#calculator"]');
      await page.waitForTimeout(80);
      const r = await page.evaluate(() => ({ top: document.getElementById('calculator').getBoundingClientRect().top,
        bar: document.querySelector('header.bar').getBoundingClientRect().bottom, open: document.querySelector('details.menu').open,
        focus: document.activeElement.tagName, wide: document.querySelector('header.bar').hasAttribute('data-wide') }));
      assert(r.top >= r.bar - 1, `${width}: target top ${r.top} under header ${r.bar}`);
      if (open) { assert(!r.open); assert.match(r.focus, /^H[1-3]$/); }
    }
    for (const key of ['caio#calculator', 'en/caio#calculator']) {
      await page.setViewportSize({ width: 393, height: 800 }); await page.goto(base + '/' + key);
      await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(80);
      const r = await page.evaluate(() => [document.getElementById('calculator').getBoundingClientRect().top, document.querySelector('header.bar').getBoundingClientRect().bottom]);
      assert(r[0] >= r[1] - 1, key + ' ' + r);
    }
  });
  await checkAsync('the header shows and sticks from the top on every page; home turns ivory after the hero', async () => {
    for (const key of PAGES) {
      await page.setViewportSize({ width: 393, height: 800 }); await page.goto(base + '/' + (key === '' ? '' : key === 'en' ? 'en/' : key));
      const at0 = await page.evaluate(() => { const b = document.querySelector('header.bar'), s = getComputedStyle(b); return [b.getBoundingClientRect().top, s.opacity, s.visibility, s.position, b.dataset.tone]; });
      assert(at0[0] >= 0 && at0[0] < 24 && at0[1] === '1' && at0[2] === 'visible' && at0[3] === 'sticky', key + ' ' + at0);
      assert.equal(at0[4], key === '' || key === 'en' ? 'dark' : 'light', key);
      await page.evaluate(() => window.scrollTo(0, 2400)); await page.waitForTimeout(80);
      const after = await page.evaluate(() => [document.querySelector('header.bar').getBoundingClientRect().top, document.querySelector('header.bar').dataset.tone]);
      assert(Math.abs(after[0]) < 1, key + ' sticks: ' + after[0]);
      assert.equal(after[1], 'light', key);
    }
    await page.goto(base + '/'); await page.waitForTimeout(50);
    const edge = await page.evaluate(async () => {
      const hero = document.querySelector('.slide.cover'), bar = document.querySelector('header.bar');
      const y = hero.getBoundingClientRect().bottom + scrollY - bar.getBoundingClientRect().height;
      window.scrollTo(0, y - 4); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const before = bar.dataset.tone;
      window.scrollTo(0, y + 4); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      return [before, bar.dataset.tone];
    });
    assert.deepEqual(edge, ['dark', 'light']);
    await page.evaluate(() => window.scrollTo(0, 0)); await page.waitForTimeout(50);
    await page.click('header summary');
    assert.equal(await page.evaluate(() => getComputedStyle(document.querySelector('.menu-panel')).backgroundColor), 'rgb(250, 246, 236)');
  });
}, { reducedMotion: 'no-preference' });

await withBrowser(async ({ context, base }) => {
  const page = await context.newPage();
  await checkAsync('reduced motion: no header transition', async () => {
    await page.goto(base + '/');
    const durations = await page.evaluate(() => [...document.querySelectorAll('header.bar, header.bar summary, header.bar a')]
      .map(el => getComputedStyle(el).transitionDuration).filter(d => d.split(',').some(v => parseFloat(v) > 0)));
    assert.deepEqual(durations, []);
  });
});

await withBrowser(async ({ context, base }) => {
  const page = await context.newPage();
  await checkAsync('without the script the disclosure works at every width and home stays dark', async () => {
    for (const width of [320, 1440]) {
      await page.setViewportSize({ width, height: 800 }); await page.goto(base + '/');
      await page.click('header summary');
      const r = await page.evaluate(() => ({ open: document.querySelector('details.menu').open, links: [...document.querySelectorAll('.menu-nav a')].filter(a => a.getBoundingClientRect().height >= 44).length,
        lang: document.querySelectorAll('.menu-panel .lang a').length, tone: document.querySelector('header.bar').dataset.tone }));
      assert.deepEqual(r, { open: true, links: 5, lang: 2, tone: 'dark' });
      await page.evaluate(() => window.scrollTo(0, 3000));
      assert(Math.abs(await page.evaluate(() => document.querySelector('header.bar').getBoundingClientRect().top)) < 1);
    }
  });
}, { javaScriptEnabled: false });

if (failures.length) { console.error(`${failures.length} failed`); process.exitCode = 1; }
