import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { mkdtemp, readFile, readdir, rm } from 'node:fs/promises';
import { dirname, extname, join, resolve, sep } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';

export const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
export const leadRoute = '**/hooks/**/webhook-trigger/**';
export async function withBrowser(check, contextOptions = {}) {
  let server, browser, temporary;
  try {
    assert(process.env.PLAYWRIGHT_CORE, 'Set PLAYWRIGHT_CORE.');
    assert(process.env.CHROMIUM_PATH, 'Set CHROMIUM_PATH.');
    const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_CORE);
    const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.woff': 'font/woff', '.png': 'image/png', '.webp': 'image/webp' };
    server = createServer(async (request, response) => {
      try {
        const pathname = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
        let path = resolve(root, '.' + pathname);
        assert(path === root || path.startsWith(root + sep));
        if (pathname.endsWith('/')) path = join(path, 'index.html');
        else if (!extname(path)) path += '.html';
        const bytes = await readFile(path);
        response.writeHead(200, { 'Content-Type': types[extname(path)] || 'application/octet-stream' });
        response.end(bytes);
      } catch { response.writeHead(404); response.end(); }
    });
    await new Promise((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); });
    const base = 'http://127.0.0.1:' + server.address().port;
    temporary = await mkdtemp(join(tmpdir(), 'ophiasoul-check-'));
    browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH, headless: true, args: ['--no-sandbox'], env: { ...process.env, TMPDIR: temporary } });
    const context = await browser.newContext({ acceptDownloads: true, reducedMotion: 'reduce', ...contextOptions });
    await context.route('**/*', route => {
      const url = new URL(route.request().url());
      return url.origin === base || !/^https?:$/.test(url.protocol) ? route.continue() : route.abort();
    });
    await check({ context, base, temporary });
    await context.close();
  } catch (error) { console.error('FAIL: ' + error.message); process.exitCode = 1; }
  finally {
    if (browser) await browser.close();
    if (server) await new Promise(resolve => server.close(resolve));
    if (temporary) await rm(temporary, { recursive: true, force: true });
  }
}

export async function interceptLead(page) {
  await page.route(leadRoute, route => route.fulfill({ status: 200, body: '{}' }));
}

async function servedPages() {
  const config = await readFile(join(root, '_config.yml'), 'utf8');
  const block = config.match(/^exclude:\s*\n((?:[ \t]+.*\n|\s*\n)*)/m)?.[1] || '';
  const excludes = block.split('\n').map(line => line.match(/^\s+-\s+([^#]+)/)?.[1]?.trim().replace(/^['"]|['"]$/g, '')).filter(Boolean);
  const paths = [];
  async function walk(folder, prefix = '') {
    for (const entry of await readdir(folder, { withFileTypes: true })) {
      const name = prefix + entry.name;
      if (entry.name.startsWith('.') || excludes.some(excluded => name === excluded || name.startsWith(excluded + '/'))) continue;
      if (entry.isDirectory()) await walk(join(folder, entry.name), name + '/');
      else if (name.endsWith('.html')) paths.push(name);
    }
  }
  await walk(root);
  return paths;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await withBrowser(async ({ context, base }) => {
    const page = await context.newPage();
    await interceptLead(page);
    for (const path of ['caio.html', 'en/caio.html']) {
      for (const width of [320, 375, 768]) {
        await page.setViewportSize({ width, height: 900 });
        await page.goto(base + '/' + path);
        await page.evaluate(() => document.fonts.ready);
        const labels = await page.locator('.flow-labels li').evaluateAll(items => items.map(item => {
          const r = item.getBoundingClientRect();
          const text = item.textContent;
          const words = [];
          const walker = document.createTreeWalker(item, NodeFilter.SHOW_TEXT);
          for (let node; (node = walker.nextNode());) {
            for (const match of node.textContent.matchAll(/\S+/gu)) {
              const range = document.createRange();
              range.setStart(node, match.index);
              range.setEnd(node, match.index + match[0].length);
              const rects = [...range.getClientRects()];
              words.push({ word: match[0], tops: rects.map(rect => rect.top),
                fits: rects.every(rect => rect.left >= r.left - 1 && rect.right <= r.right + 1) });
            }
          }
          return { text, words, fontSize: parseFloat(getComputedStyle(item).fontSize),
            scroll: item.scrollWidth, client: item.clientWidth, left: r.left, right: r.right, top: r.top, bottom: r.bottom };
        }));
        assert.equal(labels.length, 3);
        labels.forEach((label, i) => {
          assert(!label.text.includes('\u00ad'), path + ' ' + width + ': soft hyphen');
          assert(label.fontSize >= 11, path + ' ' + width + ': font below 11 px');
          for (const word of label.words) {
            assert(word.tops.length > 0 && Math.max(...word.tops) - Math.min(...word.tops) <= 1,
              path + ' ' + width + ': split word ' + word.word);
            assert(word.fits, path + ' ' + width + ': word outside label ' + word.word);
          }
          assert(label.scroll <= label.client, `${path} ${width}: label overflow`);
          labels.slice(i + 1).forEach(other => assert(!(label.left < other.right && label.right > other.left && label.top < other.bottom && label.bottom > other.top), `${path} ${width}: labels overlap`));
        });
      }
    }
    const paths = await servedPages();
    assert(paths.includes('404.html') && paths.includes('questionnaire-joe-sampson.html') && paths.includes('quien-esta-detras.html') && paths.includes('en/about.html'));
    for (const reducedMotion of ['reduce', 'no-preference']) {
      await page.emulateMedia({ reducedMotion });
      for (const path of paths) {
        for (const width of [320, 375]) {
          await page.setViewportSize({ width, height: 900 });
          await page.goto(base + '/' + path);
          await page.evaluate(() => document.fonts.ready);
          // the two About pages carry a second strip, the certifications carousel; every other page has exactly one
          const strips = ['quien-esta-detras.html', 'en/about.html'].includes(path) ? 2 : 1;
          assert.equal(await page.locator('.logo-strip').count(), strips, `${path}: expected exactly ${strips} logo strip(s)`);
          assert(await page.evaluate(w => document.documentElement.scrollWidth <= w, width), `${path} ${width} ${reducedMotion}: horizontal page overflow`);
        }
      }
    }
    console.log(`PASS: flow labels at 320, 375 and 768 px; ${paths.length} served pages without horizontal overflow at 320 and 375 px.`);
  });
}
