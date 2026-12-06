// Filters on the Stream Labs page.
// Run: bundle exec jekyll build && node --test scripts/tests/test_lab_filters.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';
import { open, root, skip } from './browser.mjs';

const LABS = '/standards/stream/labs/';
const labs = JSON.parse(readFileSync(join(root, '_data/stream_labs.json')));
const touching = id => labs.filter(lab => lab.footprint.some(cell => cell.id === id && cell.relation)).map(lab => lab.title);
const touches = (lab, id) => lab.footprint.some(cell => cell.id === id && cell.relation);
// Expectations follow the page's own rules (assets/js/stream-lab-filters.js), so new Labs do not break them:
// a group is offered when choosing one of its values would leave some Lab out; sorting from SORT_FROM Labs.
const SORT_FROM = Number(readFileSync(join(root, 'assets/js/stream-lab-filters.js'), 'utf8').match(/SORT_FROM\s*=\s*(\d+)/)[1]);
const differs = valuesOf => {
  const counts = new Map();
  labs.forEach(lab => valuesOf(lab).forEach(value => counts.set(value, (counts.get(value) || 0) + 1)));
  return [...counts.values()].some(count => count < labs.length);
};
const offered = [
  'section',
  ...(differs(lab => [lab.status]) ? ['status'] : []),
  ...(differs(lab => [lab.counts.pages ? 'pages' : '', lab.counts.runs ? 'runs' : ''].filter(Boolean)) ? ['has'] : []),
  ...(differs(lab => lab.author ? [lab.author] : []) ? ['by'] : []),
  ...(labs.length >= SORT_FROM ? ['sort'] : []),
];
const shown = page => page.$$eval('.lab-card:not([hidden]) h3', all => all.map(x => x.textContent.trim()));
const groups = page => page.$$eval('[data-filter-group]', all => all.map(x => x.dataset.filterGroup));
const ready = async (t, url = LABS, options) => {
  const page = await open(t, url, options);
  await page.waitForSelector('.lab-filters.is-ready', { state: 'attached' });
  return page;
};

// Six Labs that differ in status and author, copied from the first real card.
const six = html => {
  const card = html.match(/<article class="lab-card"[\s\S]*?<\/article>/)[0];
  const copies = ['accepted', 'rejected', 'open', 'accepted'].map((status, i) => card
    .replace(/data-status="[^"]*"/, `data-status="${status}"`)
    .replace(/data-author="[^"]*"/, `data-author="${i % 2 ? 'Claude' : 'Muse'}"`)
    .replace(/data-touched="[^"]*"/, `data-touched="${10 + i}"`)
    .replace(/(<h3><a [^>]*>)[^<]*/, `$1Copy ${i}`));
  return html.replace(card, card + copies.join(''));
};

test('only the filters that tell Labs apart are offered', { skip }, async t => {
  const page = await ready(t);
  assert.deepEqual(await groups(page), offered);
  assert.equal((await shown(page)).length, labs.length);
  assert.equal(await page.locator('.lab-section-filter button').count(), 15);
  assert.deepEqual(page.errors, []);
});

test('a design section narrows the Labs, stays in the address and clears', { skip }, async t => {
  const page = await ready(t);
  await page.click('.lab-section-filter button[data-value="kernel-identity"]');
  assert.deepEqual(await shown(page), touching('kernel-identity'));
  assert.match(page.url(), /section=kernel-identity/);
  assert.match(await page.locator('.lab-filter-count').innerText(), new RegExp(`Showing ${touching('kernel-identity').length} of ${labs.length}`));
  await page.click('.lab-filter-clear');
  assert.equal((await shown(page)).length, labs.length);
  assert.doesNotMatch(page.url(), /section=/);
});

test('two sections show either; a second group must also match', { skip }, async t => {
  const page = await ready(t);
  await page.click('.lab-section-filter button[data-value="kernel-identity"]');
  await page.click('.lab-section-filter button[data-value="verbs-and-phases"]');
  const either = labs.filter(lab => touches(lab, 'kernel-identity') || touches(lab, 'verbs-and-phases'));
  assert.equal((await shown(page)).length, either.length);
  await page.click('[data-filter-group="has"] button[data-value="pages"]');
  assert.deepEqual(await shown(page), either.filter(lab => lab.counts.pages).map(lab => lab.title));
});

test('a section no Lab touches cannot be chosen', { skip }, async t => {
  const page = await ready(t);
  assert.equal(await page.isDisabled('.lab-section-filter button[data-value="loom"]'), true);
});

test('a shared address restores the filters', { skip }, async t => {
  const page = await ready(t, `${LABS}?section=kernel-identity`);
  assert.deepEqual(await shown(page), touching('kernel-identity'));
  assert.equal(await page.getAttribute('.lab-section-filter button[data-value="kernel-identity"]', 'aria-pressed'), 'true');
});

test('status, author and sorting appear once there is something to tell apart', { skip }, async t => {
  const page = await ready(t, LABS, { rewrite: six });
  assert.deepEqual(await groups(page), ['section', 'status', 'has', 'by', 'sort']);
  await page.click('[data-filter-group="status"] button[data-value="accepted"]');
  assert.equal((await shown(page)).length, 2);
  await page.click('[data-filter-group="by"] button[data-value="Claude"]');
  assert.deepEqual(await shown(page), ['Copy 3']);
  await page.click('.lab-filter-clear');
  await page.selectOption('[data-filter-group="sort"] select', 'sections');
  assert.deepEqual((await shown(page)).slice(0, 4), ['Copy 3', 'Copy 2', 'Copy 1', 'Copy 0']);
});

test('on a phone the filters fit the screen', { skip }, async t => {
  const page = await ready(t, LABS, { width: 390, rewrite: six });
  const over = await page.evaluate(() => [...document.querySelectorAll('.lab-filters *')]
    .filter(e => e.getBoundingClientRect().right > document.documentElement.clientWidth + 1).length);
  assert.equal(over, 0);
});
