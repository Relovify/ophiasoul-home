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
      return { x: box.left + box.width / 2, y: box.top + box.height / 2, right: box.right };
    });
  };
  const tap = async point => {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: point.x, y: point.y }] });
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await page.waitForTimeout(300);
  };
  for (const path of ['caio.html', 'en/caio.html']) {
    await page.goto(new URL(path, base + '/').href);
    await page.waitForFunction(() => !document.getElementById('f-people-0').disabled);
    const field = '#f-people-0';
    assert(await page.evaluate(() => matchMedia('(pointer: coarse)').matches), path + ': coarse pointer not emulated');
    assert.equal(await page.locator('input[type="range"]').count(), 0, path + ': no range sliders remain');
    await tap(await center('#department-0 > summary'));
    assert(await page.locator('#department-0').evaluate(element => element.open), path + ': a tap on the summary did not open the department');
    for (const selector of [field, 'label[for="f-people-0"]', '#f-people-0-up', '#include-0']) {
      const start = await center(selector);
      const value = await page.locator(field).inputValue();
      const included = await page.locator('#include-0').isChecked();
      const before = await page.evaluate(() => window.scrollY);
      await swipe(start, 0, 300);
      const after = await page.evaluate(() => window.scrollY);
      assert(before - after >= 150, path + ': vertical swipe from ' + selector + ' moved only ' + (before - after) + ' px');
      assert.equal(await page.locator(field).inputValue(), value, path + ': vertical swipe from ' + selector + ' changed the value');
      assert.equal(await page.locator('#include-0').isChecked(), included, path + ': vertical swipe from ' + selector + ' changed the checkbox');
    }
    const value = Number(await page.locator(field).inputValue());
    await tap(await center('#f-people-0-up'));
    assert.equal(Number(await page.locator(field).inputValue()), value + 0.5, path + ': a tap on + did not add 0.5');
    await tap(await center('#f-people-0-down'));
    assert.equal(Number(await page.locator(field).inputValue()), value, path + ': a tap on − did not remove 0.5');
    for (const selector of ['#f-people-0-up', '#f-people-0-down', '#f-cost-0-up', '#f-cost-0-down']) {
      const size = await page.locator(selector).evaluate(element => { const r = element.getBoundingClientRect(); return [r.width, r.height]; });
      assert(size[0] >= 44 && size[1] >= 44, path + ': ' + selector + ' is smaller than 44 x 44');
    }
    const traps = await page.locator(field).evaluate(element => {
      const traps = [];
      for (let parent = element.parentElement; parent && parent !== document.body; parent = parent.parentElement) {
        if (/(auto|scroll)/.test(getComputedStyle(parent).overflowY) && parent.scrollHeight > parent.clientHeight + 1) traps.push(parent.className);
      }
      return traps;
    });
    assert.deepEqual(traps, [], path + ': nested phone scroll containers');
    console.log('PASS ' + path + ': field, label, stepper and checkbox vertical swipes scroll at least 150 px; taps step by 0.5; steppers are 44 px.');
    for (const width of [320, 375, 768, 1280]) {
      await page.setViewportSize({ width, height: 812 });
      const layout = await page.evaluate(() => {
        const box = element => {
          const r = element.getBoundingClientRect();
          return { x: r.x, y: r.y, right: r.right, bottom: r.bottom };
        };
        return {
          rows: [...document.querySelectorAll('.department-share:not([hidden])')].map(row =>
            ['.share-name', '.share-value', '.share-track'].map(part => box(row.querySelector(part)))),
          steps: [...document.querySelectorAll('.reinvest-steps > li')].map(box),
          sizes: [...document.querySelectorAll('.size-card')].map(box),
          width: document.documentElement.clientWidth,
          scrollWidth: document.documentElement.scrollWidth,
        };
      });
      assert(layout.scrollWidth <= layout.width, path + ': horizontal page scroll at ' + width);
      assert.equal(layout.rows.length, 7);
      assert.equal(layout.steps.length, 4);
      const overlaps = (a, b) => a.x < b.right - 1 && a.right > b.x + 1 && a.y < b.bottom - 1 && a.bottom > b.y + 1;
      for (const group of [...layout.rows, layout.steps, layout.sizes]) {
        group.forEach((item, index) => {
          assert(item.x >= 0 && item.right <= layout.width + 1, path + ': item outside viewport at ' + width);
          for (const other of group.slice(index + 1)) assert(!overlaps(item, other), path + ': overlap at ' + width);
        });
      }
      if (width >= 375) assert(layout.sizes[0].y === layout.sizes[1].y, path + ': size cards are not paired at ' + width);
    }
    await page.setViewportSize({ width: 375, height: 812 });
    console.log('PASS ' + path + ': bars, steps and size cards stay inside the viewport without overlap at 320, 375, 768 and 1280 px.');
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
