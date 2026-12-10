#!/usr/bin/env node
// One second on a typical Mexican 4G phone connection (about 10 Mbit/s)
// leaves about 0.6 s of transfer, about 750 KB. Desktop broadband is at
// least five times faster. Keep reserve with these phone/desktop limits.
export const PHONE_BUDGET_BYTES = 512_000;
export const DESKTOP_BUDGET_BYTES = 1_024_000;
export const IMAGE_BUDGET_BYTES = 256_000;

import { spawn } from 'node:child_process';
import { createReadStream, existsSync, mkdtempSync, readFileSync, realpathSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { dirname, extname, isAbsolute, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { gzipSync } from 'node:zlib';
import { setTimeout as delay } from 'node:timers/promises';

const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const HERE = dirname(fileURLToPath(import.meta.url));
const TEXT_TYPES = new Set(['.html', '.htm', '.css', '.js', '.mjs', '.svg', '.json']);
const IMAGE_TYPES = new Set(['.svg', '.png', '.jpg', '.jpeg', '.webp', '.avif', '.gif', '.ico', '.bmp']);
const DEVICES = [
  { name: 'phone', width: 375, height: 812, deviceScaleFactor: 2, mobile: true },
  { name: 'desktop', width: 1440, height: 900, deviceScaleFactor: 1, mobile: false },
];

export function transferSize(path, data) {
  return TEXT_TYPES.has(extname(path).toLowerCase()) ? gzipSync(data, { level: 9 }).length : data.length;
}

function localFile(root, url) {
  const path = resolve(root, '.' + decodeURIComponent(new URL(url).pathname));
  if (path !== root && !path.startsWith(root + sep)) throw new Error('Path outside site root');
  let file = path;
  if (existsSync(file) && statSync(file).isDirectory()) file = join(file, 'index.html');
  else if (!existsSync(file) && !extname(file) && existsSync(file + '.html')) file += '.html';
  file = realpathSync(file);
  if (!file.startsWith(root + sep) || !statSync(file).isFile()) throw new Error('Not a site file');
  return file;
}

// Queries identify distinct requests; fragments never reach the server.
// Repeated responses for one URL count once, without guessing CSS or picture choices.
export function accountResponses(root, origin, page, device, responses, errors = []) {
  root = realpathSync(root);
  const files = new Map(), external = new Set(), failures = [...errors], seen = new Set();
  for (const response of responses) {
    const url = new URL(response.url);
    if (!['http:', 'https:', 'ws:', 'wss:'].includes(url.protocol)) continue;
    url.hash = '';
    if (url.origin !== origin) { external.add(url.href); continue; }
    if (seen.has(url.href)) continue;
    seen.add(url.href);
    try {
      if (response.status >= 400) throw new Error(`HTTP ${response.status}`);
      const path = localFile(root, url.href), data = readFileSync(path);
      const bytes = transferSize(path, data);
      const image = response.type === 'Image' || response.mimeType?.startsWith('image/') || IMAGE_TYPES.has(extname(path).toLowerCase());
      files.set(url.href, { path: relative(root, path).split(sep).join('/') + url.search, bytes, image });
    } catch { failures.push(`local response could not be measured: ${url.pathname}${url.search}`); }
  }
  const entries = [...files.values()], total = entries.reduce((sum, file) => sum + file.bytes, 0);
  const budget = device === 'phone' ? PHONE_BUDGET_BYTES : DESKTOP_BUDGET_BYTES;
  if (total > budget) failures.push(`page ${total} bytes exceeds ${budget} bytes`);
  if (device === 'phone') {
    for (const file of entries) {
      if (file.image && file.bytes > IMAGE_BUDGET_BYTES) failures.push(`image ${file.path}: ${file.bytes} bytes exceeds ${IMAGE_BUDGET_BYTES} bytes`);
    }
  }
  return { page, device, total, budget, files: entries, largest: [...entries].sort((a, b) => b.bytes - a.bytes || a.path.localeCompare(b.path)).slice(0, 3), external: [...external].sort(), failures };
}

async function serve(root) {
  root = realpathSync(root);
  const mime = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp', '.avif': 'image/avif', '.bmp': 'image/bmp', '.woff': 'font/woff', '.woff2': 'font/woff2' };
  const server = createServer((request, response) => {
    try {
      const file = localFile(root, new URL(request.url, 'http://127.0.0.1').href);
      response.writeHead(200, { 'Content-Type': mime[extname(file).toLowerCase()] || 'application/octet-stream', 'Content-Length': statSync(file).st_size, 'Cache-Control': 'no-store' });
      const stream = createReadStream(file);
      stream.on('error', () => response.destroy()); stream.pipe(response);
    } catch { response.writeHead(404); response.end('Not found'); }
  });
  await new Promise((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); });
  return { origin: `http://127.0.0.1:${server.address().port}`, close: () => new Promise(resolve => { server.close(resolve); server.closeAllConnections(); }) };
}

class CDP {
  constructor(socket) {
    this.socket = socket; this.next = 0; this.pending = new Map(); this.listeners = new Set();
    socket.addEventListener('message', event => {
      const message = JSON.parse(event.data);
      if (message.id) {
        const pending = this.pending.get(message.id);
        if (!pending) return;
        clearTimeout(pending.timer); this.pending.delete(message.id);
        if (message.error) pending.reject(new Error(message.error.message)); else pending.resolve(message.result);
      } else for (const listener of this.listeners) listener(message);
    });
    socket.addEventListener('close', () => this.abort(new Error('Chrome DevTools connection closed')));
    socket.addEventListener('error', () => this.abort(new Error('Chrome DevTools connection failed')));
  }
  abort(error) {
    for (const pending of this.pending.values()) { clearTimeout(pending.timer); pending.reject(error); }
    this.pending.clear();
  }
  send(method, params = {}, sessionId) {
    const id = ++this.next;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => { this.pending.delete(id); reject(new Error(`Chrome timed out: ${method}`)); }, 10_000);
      this.pending.set(id, { resolve, reject, timer });
      this.socket.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
    });
  }
  close() { this.abort(new Error('Chrome DevTools connection closed')); this.socket.close(); }
}

async function launchChrome(profile) {
  const child = spawn(CHROME, ['--headless=new', '--disable-gpu', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--disable-extensions', '--no-first-run', '--no-default-browser-check', '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=0', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1', `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });
  let ended = false, launchError;
  child.once('error', error => { launchError = error; ended = true; });
  child.once('exit', () => { ended = true; });
  async function stop() {
    if (ended) return;
    const exit = new Promise(resolve => child.once('exit', resolve));
    child.kill('SIGTERM'); await Promise.race([exit, delay(2000)]);
    if (!ended) { child.kill('SIGKILL'); await exit; }
  }
  try {
    const portFile = join(profile, 'DevToolsActivePort'), deadline = Date.now() + 15_000;
    while (!existsSync(portFile)) {
      if (ended) throw new Error(launchError ? 'Google Chrome could not start' : 'Google Chrome exited before DevTools was ready');
      if (Date.now() > deadline) throw new Error('Google Chrome DevTools startup timed out');
      await delay(50);
    }
    const [port] = readFileSync(portFile, 'utf8').trim().split('\n');
    const version = await fetch(`http://127.0.0.1:${port}/json/version`, { signal: AbortSignal.timeout(5000) }).then(r => r.json());
    const socket = new WebSocket(version.webSocketDebuggerUrl), cdp = new CDP(socket);
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error('Chrome DevTools connection timed out')), 5000);
      socket.addEventListener('open', () => { clearTimeout(timer); resolve(); }, { once: true });
      socket.addEventListener('error', () => { clearTimeout(timer); reject(new Error('Chrome DevTools connection failed')); }, { once: true });
    });
    return { cdp, stop };
  } catch (error) { await stop(); throw error; }
}

async function loadPage(cdp, root, origin, page, device) {
  const { browserContextId } = await cdp.send('Target.createBrowserContext');
  let listener;
  const responses = [], errors = [], pending = new Set(), loadedLoaders = new Set();
  let activity = Date.now();
  try {
    const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank', browserContextId });
    const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
    const send = (method, params) => cdp.send(method, params, sessionId);
    listener = message => {
      if (message.sessionId !== sessionId) return;
      const p = message.params;
      if (message.method === 'Fetch.requestPaused') {
        const url = new URL(p.request.url), external = ['http:', 'https:', 'ws:', 'wss:'].includes(url.protocol) && url.origin !== origin;
        if (external) responses.push({ url: url.href });
        // Block outside requests before a connection. List them without counting them.
        send(external ? 'Fetch.failRequest' : 'Fetch.continueRequest', external ? { requestId: p.requestId, errorReason: 'BlockedByClient' } : { requestId: p.requestId }).catch(() => errors.push('request interception failed'));
      }
      if (message.method === 'Network.requestWillBeSent') { pending.add(p.requestId); activity = Date.now(); }
      if (message.method === 'Network.responseReceived') responses.push({ ...p.response, type: p.type });
      if (message.method === 'Network.loadingFinished' || message.method === 'Network.loadingFailed') {
        pending.delete(p.requestId); activity = Date.now();
        if (message.method === 'Network.loadingFailed' && !p.blockedReason && p.errorText !== 'net::ERR_BLOCKED_BY_CLIENT') errors.push(`request failed: ${p.errorText}`);
      }
      if (message.method === 'Page.lifecycleEvent' && p.name === 'load') { loadedLoaders.add(p.loaderId); activity = Date.now(); }
    };
    cdp.listeners.add(listener);
    await send('Page.enable'); await send('Page.setLifecycleEventsEnabled', { enabled: true });
    await send('Network.enable');
    await send('Network.setCacheDisabled', { cacheDisabled: true });
    await send('Network.setBypassServiceWorker', { bypass: true });
    await send('Fetch.enable', { patterns: [{ urlPattern: '*', requestStage: 'Request' }] });
    await send('Emulation.setDeviceMetricsOverride', { width: device.width, height: device.height, deviceScaleFactor: device.deviceScaleFactor, mobile: device.mobile, screenWidth: device.width, screenHeight: device.height });
    await send('Emulation.setTouchEmulationEnabled', { enabled: device.mobile });
    await send('Emulation.setEmulatedMedia', { media: 'screen', features: [{ name: 'prefers-color-scheme', value: 'light' }] });
    const navigation = await send('Page.navigate', { url: origin + '/' + page.split('/').map(encodeURIComponent).join('/') });
    if (navigation.errorText) throw new Error(`navigation failed: ${navigation.errorText}`);
    const deadline = Date.now() + 45_000;
    while (!loadedLoaders.has(navigation.loaderId) || pending.size || Date.now() - activity < 1500) {
      if (Date.now() > deadline) throw new Error('load event plus 1.5 s of network idle timed out');
      await delay(50);
    }
  } catch (error) { errors.push(error.message); }
  finally {
    if (listener) cdp.listeners.delete(listener);
    await cdp.send('Target.disposeBrowserContext', { browserContextId });
  }
  return accountResponses(root, origin, page, device.name, responses, errors);
}

export async function measurePages(root, pages) {
  if (!existsSync(CHROME)) throw new Error(`Google Chrome not found at ${CHROME}`);
  const profile = mkdtempSync(join(HERE, '.page-weight-chrome-'));
  let server, chrome;
  try {
    server = await serve(root); chrome = await launchChrome(profile);
    const results = [];
    for (const page of [...new Set(pages)].sort()) {
      for (const device of DEVICES) results.push(await loadPage(chrome.cdp, root, server.origin, page, device));
    }
    return results;
  } finally {
    if (chrome) { chrome.cdp.close(); await chrome.stop(); }
    if (server) await server.close();
    rmSync(profile, { recursive: true, force: true });
  }
}

function printReport(results) {
  for (const result of results) {
    const largest = result.largest.map(file => `${file.path} ${file.bytes} bytes`).join('; ') || 'no files';
    console.log(`${result.failures.length ? 'FAIL' : 'PASS'} ${result.page} | ${result.device} | ${result.total} bytes (${(result.total / 1024).toFixed(2)} KB) | ${largest}`);
    for (const failure of result.failures) console.log(`FAIL ${result.page} | ${result.device}: ${failure}`);
    for (const url of result.external) console.log(`EXTERNAL ${result.page} | ${result.device}: ${url}`);
  }
}

function bmp(width, height) {
  const pixels = Math.ceil(width * 3 / 4) * 4 * height, data = Buffer.alloc(54 + pixels, 128);
  data.fill(0, 0, 54); data.write('BM'); data.writeUInt32LE(data.length, 2); data.writeUInt32LE(54, 10);
  data.writeUInt32LE(40, 14); data.writeInt32LE(width, 18); data.writeInt32LE(height, 22);
  data.writeUInt16LE(1, 26); data.writeUInt16LE(24, 28); data.writeUInt32LE(pixels, 34);
  return data;
}

async function selfTest() {
  const root = mkdtempSync(join(HERE, '.page-weight-fixture-'));
  try {
    writeFileSync(join(root, 'large.bmp'), bmp(256, 800)); // 600 KB plus BMP header.
    writeFileSync(join(root, 'small.bmp'), bmp(256, 133)); // Approximately 100 KB.
    for (const [page, image] of [['fail', 'large'], ['pass', 'small']]) {
      writeFileSync(join(root, `${page}.html`), `<meta name="viewport" content="width=device-width"><link rel="icon" href="data:,"><img src="${image}.bmp">`);
    }
    const results = await measurePages(root, ['fail.html', 'pass.html']);
    printReport(results);
    const bad = results.find(r => r.page === 'fail.html' && r.device === 'phone');
    if (bad.failures.length !== 2 || !bad.files.some(f => f.path === 'large.bmp') || results.filter(r => r !== bad).some(r => r.failures.length)) throw new Error('self-test: 600 KB must fail phone page/image limits; 100 KB must pass both devices');
    console.log('PASS self-test: browser rejected the 600 KB image and accepted the 100 KB page');
  } finally { rmSync(root, { recursive: true, force: true }); }
}

async function main() {
  if (process.argv.slice(2).join(' ') === '--self-test') { await selfTest(); return; }
  if (process.argv.length !== 2) throw new Error('Use python3 tools/check_page_weight.py or --self-test');
  const { root, pages } = JSON.parse(readFileSync(0, 'utf8'));
  if (!isAbsolute(root) || !Array.isArray(pages) || !pages.length) throw new Error('A site root and built page list are required');
  const results = await measurePages(root, pages);
  printReport(results);
  if (results.some(r => r.failures.length)) process.exitCode = 1;
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  main().catch(error => { console.error(`page-weight: ${error.message}`); process.exitCode = 1; });
}
