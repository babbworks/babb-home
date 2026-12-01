// The verb table's own buttons, used from inside its exhibit tab.
// Run: bundle exec jekyll build && node --test scripts/tests/test_lab_exhibits.mjs
import assert from 'node:assert/strict';
import test from 'node:test';
import { open, skip } from './browser.mjs';

const EXHIBITS = '/standards/stream/labs/2026-11-30-primitives-verbs-lineage-muse/exhibits/';

test('export saves a file and reset clears after confirming', { skip }, async t => {
  const page = await open(t, EXHIBITS);
  const table = page.frameLocator('.lab-view iframe[src]').first();
  await table.locator('input.yourverb').first().fill('CHECK');
  assert.match(await table.locator('#counter').innerText(), /^1 of 128/);
  const [download] = await Promise.all([page.waitForEvent('download'), table.locator('#exportJson').click()]);
  assert.equal(download.suggestedFilename(), 'verb-table-0-127-my-version.json');
  page.once('dialog', dialog => dialog.accept());
  await table.locator('#resetBtn').click();
  await page.waitForTimeout(200);
  assert.match(await table.locator('#counter').innerText(), /^0 of 128/);
});
