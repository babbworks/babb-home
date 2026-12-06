// A headless browser against the built site, for the note tests.
// Needs playwright-core (set PLAYWRIGHT_CORE to its index.mjs if it is not
// installed here) and Chromium or Chrome (CHROMIUM overrides the path).
// The built site is BABB_SITE, else _site.
import { existsSync, readFileSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { extname, join, normalize, resolve } from 'node:path';
import { after, before } from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const root = fileURLToPath(new URL('../../', import.meta.url));
const site = process.env.BABB_SITE ? resolve(process.env.BABB_SITE) : join(root, '_site');
const executablePath = process.env.CHROMIUM
  || ['/usr/bin/chromium', '/usr/bin/google-chrome', '/usr/bin/chromium-browser'].find(existsSync);
let chromium;
try {
  const library = process.env.PLAYWRIGHT_CORE ? pathToFileURL(process.env.PLAYWRIGHT_CORE).href : 'playwright-core';
  ({ chromium } = await import(library));
} catch { /* reported as a skip */ }
export const skip = !chromium || !executablePath ? 'playwright-core or Chromium is not available' : false;

export const rows = JSON.parse(readFileSync(join(root, '_data/telegraph/posts.json')));
export const note = rows.find(row => row.id === 'bn-b70de1719e66');
const snapshot = JSON.parse(readFileSync(join(root, '_telegraph', note.id, 'page.json')));

const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp', '.xml': 'application/xml' };
let server, browser;
export let origin;

before(async () => {
  if (skip) return;
  server = createServer((request, response) => {
    let path = join(site, normalize(decodeURIComponent(new URL(request.url, 'http://x').pathname)));
    if (existsSync(path) && statSync(path).isDirectory()) path = join(path, 'index.html');
    if (!path.startsWith(site) || !existsSync(path)) { response.writeHead(404); return response.end(); }
    response.writeHead(200, { 'content-type': types[extname(path)] || 'application/octet-stream' });
    response.end(readFileSync(path));
  });
  await new Promise(done => server.listen(0, '127.0.0.1', done));
  origin = `http://127.0.0.1:${server.address().port}`;
  browser = await chromium.launch({ executablePath, headless: true });
});
after(async () => { await browser?.close(); server?.close(); });

// Telegraph is answered from the register and a saved snapshot, so no test
// depends on the network. `published` adds posts the built site does not have.
export async function open(t, url, { width = 1280, height = 800, published = [], rewrite } = {}) {
  const context = await browser.newContext({ viewport: { width, height }, reducedMotion: 'reduce' });
  t.after(() => context.close());
  await context.route(/^https?:\/\/(?!127\.0\.0\.1)/, route => {
    const address = new URL(route.request().url());
    if (address.hostname !== 'api.telegra.ph') return route.abort();
    const wanted = decodeURIComponent(address.pathname.replace('/getPage/', ''));
    const section = wanted.startsWith('Outstack') ? 'outstack' : 'stream';
    const listed = [...published, ...rows].filter(row => row.section === section);
    const result = /^(Stream|Outstack)-Notes/.test(wanted)
      ? { content: [{ tag: 'pre', children: ['babb-notes-index/1\n' + JSON.stringify(listed)] }] }
      : snapshot;
    return route.fulfill({ contentType: 'application/json', headers: { 'access-control-allow-origin': '*' },
      body: JSON.stringify({ ok: true, result }) });
  });
  // `rewrite` changes the first page's markup, to try data the site does not have yet.
  if (rewrite) await context.route(address => address.origin === origin && address.pathname === url.split('?')[0], async route => {
    const response = await route.fetch();
    return route.fulfill({ response, body: rewrite(await response.text()) });
  });
  context.setDefaultTimeout(6000);
  context.setDefaultNavigationTimeout(30000); // the suites may run side by side
  const page = await context.newPage();
  page.errors = [];
  page.on('pageerror', error => page.errors.push(error.message));
  await page.goto(origin + url);
  return page;
}
