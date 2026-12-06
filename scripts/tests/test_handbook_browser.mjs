import { chromium } from 'playwright-core';
import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';
import { strict as assert } from 'node:assert';

// Built site: argument, else BABB_SITE, else _site. Browser: CHROMIUM, else Playwright's own.
const site = path.resolve(process.argv[2] || process.env.BABB_SITE || '_site');
const handbook = JSON.parse(await readFile('_data/handbook/stream.json', 'utf8'));
const mime = { '.html':'text/html', '.css':'text/css', '.js':'text/javascript', '.svg':'image/svg+xml', '.png':'image/png' };
const server = createServer(async (req, res) => {
  try {
    let file = path.resolve(site, '.' + decodeURIComponent(new URL(req.url, 'http://localhost').pathname));
    if (file !== site && !file.startsWith(site + path.sep)) throw Error('invalid path');
    if ((await stat(file)).isDirectory()) file = path.join(file, 'index.html');
    const data = await readFile(file); res.writeHead(200, {'Content-Type':mime[path.extname(file)] || 'application/octet-stream'}); res.end(data);
  } catch { res.writeHead(404); res.end('not found'); }
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
let browser;
try {
  browser = await chromium.launch({headless:true, ...(process.env.CHROMIUM ? {executablePath:process.env.CHROMIUM} : {})});
  for (const viewport of [{width:1440,height:900},{width:390,height:844}]) {
    const context = await browser.newContext({viewport});
    await context.addInitScript(() => { Object.defineProperty(navigator, 'clipboard', {value:{writeText:async text => { window.__handbookCopied = text; }}, configurable:true}); });
    const page = await context.newPage();
    await page.goto(`http://127.0.0.1:${server.address().port}/standards/stream/handbook/`);
    assert.equal(await page.locator('.handbook-section').count(), handbook.sections.length);
    assert.equal(await page.locator('.handbook-paths a').count(), handbook.routes.length);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'page overflows viewport');
    const example = page.locator('.handbook-code').first();
    assert.ok(await example.locator('pre').evaluate(el => parseFloat(getComputedStyle(el).fontSize) >= 12 && ['auto','scroll'].includes(getComputedStyle(el).overflowX)), 'code must be readable and scrollable');
    const copy = example.locator('[data-handbook-copy]');
    await copy.focus(); await page.keyboard.press('Tab'); await page.keyboard.press('Shift+Tab');
    assert.equal(await copy.evaluate(el => document.activeElement === el && getComputedStyle(el).outlineStyle !== 'none'), true, 'copy control needs a visible keyboard focus state');
    await page.keyboard.press('Enter');
    await page.waitForFunction(() => window.__handbookCopied && document.querySelector('[data-handbook-copy]').textContent === 'Copied');
    assert.equal(await page.evaluate(() => window.__handbookCopied), await example.locator('code').textContent());
    await page.locator('.handbook-paths a').first().click();
    assert.equal(new URL(page.url()).hash, '#' + handbook.routes[0].id);
    assert.equal(await page.locator('#' + handbook.routes[0].id).count(), 1);
    console.log(`Handbook browser checks passed at ${viewport.width}×${viewport.height}`);
    await context.close();
  }
} finally {
  if (browser) await browser.close();
  await new Promise(resolve => server.close(resolve));
}
