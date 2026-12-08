// The Notes pages in a real browser: one look and one set of controls everywhere.
// Run: bundle exec jekyll build && node --test scripts/tests/test_notes_pages.mjs
import assert from 'node:assert/strict';
import test from 'node:test';
import { note, open, rows, skip } from './browser.mjs';

const STREAM = '/standards/stream/notes/';
const mine = rows.filter(row => row.section === 'stream' && row.status === 'live');
const titles = page => page.$$eval('.note-row:not([hidden]) strong', all => all.map(x => x.textContent));
const ready = async (t, url, options) => {
  const page = await open(t, url, options);
  await page.waitForSelector('.notes-hub.is-ready');
  return page;
};

test('a category filter narrows the list and stays in the address', { skip }, async t => {
  const page = await ready(t, STREAM);
  assert.equal((await titles(page)).length, mine.length);
  await page.click('.notes-filter[data-key="category"][data-value="research"]');
  assert.equal((await titles(page)).length, mine.filter(row => row.category === 'research').length);
  assert.match(page.url(), /category=research/);
  await page.click('.notes-filter[data-key="all"]');
  assert.equal((await titles(page)).length, mine.length);
  assert.deepEqual(page.errors, []);
});

test('a series reads from its first part', { skip }, async t => {
  const page = await ready(t, `${STREAM}?series=creation`);
  const expected = mine.filter(row => row.series === 'creation')
    .sort((a, b) => a.series_order - b.series_order).map(row => row.title);
  assert.deepEqual(await titles(page), expected);
  assert.match(await page.locator('.notes-about').innerText(), /development story/);
});

test('a tag from the Categories menu filters the list and can be cleared', { skip }, async t => {
  const tag = mine.flatMap(row => row.tags)[0];
  const page = await ready(t, `${STREAM}?tag=${encodeURIComponent(tag)}`);
  assert.equal((await titles(page)).length, mine.filter(row => row.tags.includes(tag)).length);
  await page.click('.notes-tag button');
  assert.equal((await titles(page)).length, mine.length);
});

test('search finds notes and says when nothing matches', { skip }, async t => {
  const page = await ready(t, STREAM);
  await page.fill('[data-notes-search]', 'seed');
  const found = await titles(page);
  assert.ok(found.length > 0 && found.length < mine.length);
  await page.fill('[data-notes-search]', 'zzzzzz');
  assert.match(await page.locator('[data-notes-status]').innerText(), /No notes match/);
});

test('a row opens the note in place, with its side column, and leads back', { skip }, async t => {
  const page = await ready(t, STREAM);
  await page.click(`.note-row a[href="#${note.telegraph_path}"]`);
  await page.waitForSelector('.stream-article.is-annotated .note-annotation-tabs');
  assert.equal(await page.isVisible('.notes-hub'), false);
  await page.click('.stream-article a:has-text("All Stream notes")');
  await page.waitForSelector('.notes-hub', { state: 'visible' });
  assert.equal(await page.locator('.note-annotation-tabs').count(), 0);
  assert.deepEqual(page.errors, []);
});

test('a note published since the last deploy is listed', { skip }, async t => {
  const fresh = { ...note, id: 'bn-000000000001', title: 'Published after the build', date: '2026-12-01',
    telegraph_path: 'Published-after-12-01', series: undefined, series_order: undefined };
  const page = await ready(t, STREAM, { published: [fresh] });
  await page.waitForSelector('.note-row a[href="#Published-after-12-01"]');
  assert.ok((await titles(page)).includes('Published after the build'));
  assert.equal(await page.locator('.notes-month h2').first().innerText(), 'December 2026');
});

test('the site-wide page filters by section', { skip }, async t => {
  const page = await ready(t, '/notes/');
  await page.click('.notes-filter[data-key="section"][data-value="outstack"]');
  assert.equal((await titles(page)).length, rows.filter(row => row.section === 'outstack').length);
  assert.match(page.url(), /section=outstack/);
});
