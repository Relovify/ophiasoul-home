import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { dirname, extname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(import.meta.url);
assert(process.env.PLAYWRIGHT_CORE, 'Set PLAYWRIGHT_CORE to the playwright-core package path.');
assert(process.env.CHROMIUM_PATH, 'Set CHROMIUM_PATH to the Chromium executable.');
const { chromium } = require(process.env.PLAYWRIGHT_CORE);
let server, browser, temporary;
try {
  let base = process.argv[2];
  if (!base) {
    const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.woff': 'font/woff' };
    server = createServer(async (request, response) => {
      try {
        const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
        let path = resolve(root, '.' + pathname);
        if (path !== root && !path.startsWith(root + sep)) throw Error('Invalid path');
        if (pathname.endsWith('/')) path = join(path, 'index.html');
        else if (!extname(path)) path += '.html';
        const body = await readFile(path);
        response.writeHead(200, { 'Content-Type': types[extname(path)] || 'application/octet-stream' });
        response.end(body);
      } catch {
        response.writeHead(404);
        response.end();
      }
    });
    await new Promise((resolve, reject) => {
      server.once('error', reject);
      server.listen(0, '127.0.0.1', resolve);
    });
    base = 'http://127.0.0.1:' + server.address().port;
  }
  temporary = await mkdtemp(join(root, '.touch-browser-'));
  process.env.TMPDIR = temporary;
  browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH, headless: true });
  const context = await browser.newContext({ viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
  // Keep the test local even when a page includes an external resource.
  await context.route('**/*', route => new URL(route.request().url()).origin === new URL(base).origin ? route.continue() : route.abort());
  const page = await context.newPage();
  await page.route('**/hooks/**/webhook-trigger/**', route => route.fulfill({ status: 200, body: '{}' }));
  const cdp = await context.newCDPSession(page);
  const swipe = async (start, dx, dy) => {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: start.x, y: start.y }] });
    for (let step = 1; step <= 20; step++) {
      await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: start.x + dx * step / 20, y: start.y + dy * step / 20 }] });
      await page.waitForTimeout(20);
    }
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await page.waitForTimeout(600);
  };
  const center = async selector => {
    await page.locator(selector).evaluate(element => window.scrollTo(0, element.getBoundingClientRect().top + window.scrollY - 300));
    await page.waitForTimeout(100);
    return page.locator(selector).evaluate(element => {
      const box = element.getBoundingClientRect();
      if (element.type === 'range') {
        const fraction = (Number(element.value) - Number(element.min)) / (Number(element.max) - Number(element.min));
        return { x: box.left + 13 + fraction * (box.width - 26), y: box.top + box.height / 2, right: box.right - 13 };
      }
      return { x: box.left + box.width / 2, y: box.top + box.height / 2 };
    });
  };
  for (const path of ['caio.html', 'en/caio.html']) {
    await page.goto(new URL(path, base + '/').href);
    await page.waitForFunction(() => !document.querySelector('.slider').disabled);
    const slider = '#f-people-0';
    assert(await page.evaluate(() => matchMedia('(pointer: coarse)').matches), path + ': coarse pointer not emulated');
    for (const input of await page.locator('.slider').all()) {
      assert.equal(await input.evaluate(element => getComputedStyle(element).pointerEvents), 'none', path + ': native range still receives touches');
    }
    for (const selector of [slider, 'label[for="f-people-0"]']) {
      const start = await center(selector);
      const value = await page.locator(slider).inputValue();
      const before = await page.evaluate(() => window.scrollY);
      await swipe(start, 0, 300);
      const after = await page.evaluate(() => window.scrollY);
      assert(before - after >= 150, path + ': vertical swipe from ' + selector + ' moved only ' + (before - after) + ' px');
      assert.equal(await page.locator(slider).inputValue(), value, path + ': vertical swipe changed the slider');
    }
    const start = await center(slider);
    const value = await page.locator(slider).inputValue();
    await swipe(start, Math.min(100, start.right - start.x), 0);
    assert.notEqual(await page.locator(slider).inputValue(), value, path + ': horizontal swipe did not change the slider');
    const traps = await page.locator(slider).evaluate(element => {
      const traps = [];
      for (let parent = element.parentElement; parent && parent !== document.body; parent = parent.parentElement) {
        if (/(auto|scroll)/.test(getComputedStyle(parent).overflowY) && parent.scrollHeight > parent.clientHeight + 1) traps.push(parent.className);
      }
      return traps;
    });
    assert.deepEqual(traps, [], path + ': nested phone scroll containers');
    console.log('PASS ' + path + ': slider and label vertical swipes scroll at least 150 px; horizontal swipe changes the value.');
    for (const width of [320, 375, 768, 1280]) {
      await page.setViewportSize({ width, height: 812 });
      for (const horizon of [18, 24]) {
        await page.locator('#path-horizon-' + horizon).check();
        const layout = await page.evaluate(() => {
          const box = element => {
            const r = element.getBoundingClientRect();
            return { x: r.x, y: r.y, right: r.right, bottom: r.bottom };
          };
          return {
            labels: [...document.querySelectorAll('.path-milestone')].map(box),
            months: [...document.querySelectorAll('.path-milestone')].map(e => Number(e.dataset.month)),
            obstacles: ['path-plot', 'path-ticks', 'path-readout'].map(id => box(document.getElementById(id))),
            width: document.documentElement.clientWidth,
          };
        });
        assert.deepEqual(layout.months, horizon === 18 ? [6, 12, 18] : [6, 12, 18, 24]);
        const overlaps = (a, b) => a.x < b.right - 1 && a.right > b.x + 1 && a.y < b.bottom - 1 && a.bottom > b.y + 1;
        layout.labels.forEach((label, index) => {
          assert(label.x >= 0 && label.right <= layout.width + 1, path + ': milestone outside viewport at ' + width);
          for (const other of [...layout.labels.slice(index + 1), ...layout.obstacles]) assert(!overlaps(label, other), path + ': milestone overlap at ' + width);
        });
      }
    }
    await page.setViewportSize({ width: 375, height: 812 });
    console.log('PASS ' + path + ': milestone labels do not overlap at 320, 375, 768 and 1280 px, for both horizons.');
  }
  await context.close();
} catch (error) {
  console.error('FAIL: ' + error.message);
  process.exitCode = 1;
} finally {
  if (browser) await browser.close();
  if (server) await new Promise(resolve => server.close(resolve));
  if (temporary) await rm(temporary, { recursive: true, force: true });
}
