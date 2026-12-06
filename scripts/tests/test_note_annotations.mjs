// Highlights and comments on notes, in a real browser against the built site.
// Run: bundle exec jekyll build && node --test scripts/tests/test_note_annotations.mjs
import assert from 'node:assert/strict';
import test from 'node:test';
import { note, open as openPage, origin, rows, skip } from './browser.mjs';

const NOTE = `/standards/stream/notes/${note.id}/`;
const HASH = `/standards/stream/notes/#${note.telegraph_path}`;
const open = async (t, url = NOTE, options) => {
  const page = await openPage(t, url, options);
  await page.waitForSelector('.stream-article-body p');
  return page;
};

// Three highlights crowded together, one further down, one deep in the note.
async function seed(page) {
  await page.evaluate(async path => {
    const body = document.querySelector('.stream-article-body');
    const all = body.textContent;
    const long = [...body.querySelectorAll('p')].map(p => p.textContent).filter(text => text.length > 200);
    const post = { id: 'bn-b70de1719e66', path, title: 'Seeded note', section: 'stream', tags: [], date: '2026-11-28' };
    // The second passage starts a line or two below the first: two on one line cannot both be level.
    const quotes = [long[2].slice(0, 60), long[2].slice(130, 180), long[3].slice(0, 70), long[9].slice(0, 80), long[20].slice(0, 80)];
    const db = await window.BabbReaderStorage.open();
    const tx = db.transaction(['highlights', 'comments'], 'readwrite');
    quotes.forEach((text, i) => tx.objectStore('highlights').put({
      id: `h${i + 1}`, post, text, anchorStart: all.indexOf(text), createdAt: `2026-12-01T0${i}:00:00Z`,
      comments: [{ id: `c${i + 1}`, createdAt: `2026-12-01T0${i}:30:00Z`,
        text: `Comment ${i + 1} on this passage, long enough to wrap over several lines in a narrow side column.` }],
    }));
    for (let n = 10; n < 24; n++) tx.objectStore('comments').put({
      id: `general-${(n * 7) % 24}`, post, quote: '', createdAt: `2026-11-${n}T00:00:00Z`,
      text: `General comment of ${n} November. `.repeat(3),
    });
    await new Promise((done, fail) => { tx.oncomplete = done; tx.onerror = () => fail(tx.error); });
    db.close();
  }, note.telegraph_path);
  await page.reload();
  await page.waitForSelector('mark[data-highlight-id="h5"]');
  await page.waitForSelector('.note-annotation-note');
}

const settle = page => page.waitForTimeout(200);
const tab = async (page, name) => { await page.click(`.note-annotation-tabs [data-tab="${name}"]`); await settle(page); };

// Where each side note sits, and where the passage it belongs to is.
const measure = page => page.evaluate(() => {
  const box = element => element.getBoundingClientRect();
  const notes = [...document.querySelectorAll('.note-annotation-note')].map(item => {
    const mark = document.querySelector(`.stream-article-body mark[data-highlight-id="${item.dataset.highlightId}"]`);
    const r = box(item);
    return { id: item.dataset.highlightId, top: r.top, bottom: r.bottom, left: r.left,
      anchor: mark ? box(mark).top : null, focused: item.classList.contains('is-focused') };
  });
  return { notes, textRight: box(document.querySelector('.stream-article-body')).right,
    tabs: box(document.querySelector('.note-annotation-tabs')), height: innerHeight,
    overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth };
});
// The column follows a scroll or click on the next frame, which a busy machine
// can delay: wait for it, and fail only if the note never lines up.
const level = async (page, id) => {
  await page.waitForFunction(wanted => {
    const note = document.querySelector('.note-annotation-note.is-focused');
    const mark = document.querySelector(`.stream-article-body mark[data-highlight-id="${wanted}"]`);
    return note?.dataset.highlightId === wanted && mark
      && Math.abs(note.getBoundingClientRect().top - mark.getBoundingClientRect().top) <= 6;
  }, id).catch(() => {});
};
const overlapping = notes => notes.filter((a, i) => notes.slice(i + 1).some(b => a.top < b.bottom - 1 && b.top < a.bottom - 1));
const scrollToMark = async (page, id) => {
  await page.evaluate(highlight => {
    const mark = document.querySelector(`mark[data-highlight-id="${highlight}"]`);
    scrollTo({ top: mark.getBoundingClientRect().top + scrollY - innerHeight * 0.35, behavior: 'instant' });
  }, id);
  await settle(page);
};

for (const [label, url] of [['a note’s own page', NOTE], ['a note opened on the section page', HASH]]) {
  test(`${label}: loads cleanly and shows saved highlights`, { skip }, async t => {
    const page = await open(t, url);
    await seed(page);
    assert.deepEqual(page.errors, []);
    assert.equal(await page.locator('.note-annotation-note').count(), 5);
    assert.equal(await page.locator('mark[data-highlight-id="h1"]').count(), 1);
    for (const name of ['comments', 'discussion', 'highlights']) await tab(page, name);
    assert.deepEqual(page.errors, []);
  });

  test(`${label}: the side column never covers the text`, { skip }, async t => {
    for (const width of [1020, 1100, 1280, 1700]) {
      const page = await open(t, url, { width });
      await seed(page);
      const found = await measure(page);
      assert.ok(found.notes.every(n => n.left >= found.textRight + 12), `notes clear of text at ${width}`);
      assert.ok(found.tabs.left >= found.textRight + 12, `tabs in the side space at ${width}`);
      assert.ok(found.overflow <= 1, `no sideways scroll at ${width}`);
    }
  });

  test(`${label}: notes sit beside their text and make room for each other`, { skip }, async t => {
    const page = await open(t, url);
    await seed(page);
    for (const name of ['highlights', 'comments']) {
      await tab(page, name);
      for (const id of ['h1', 'h2', 'h3', 'h4', 'h5', 'h2']) {
        await scrollToMark(page, id);
        await level(page, id);
        const found = await measure(page);
        assert.deepEqual(overlapping(found.notes), [], `${name}: no overlap at ${id}`);
        const focused = found.notes.find(n => n.focused);
        assert.equal(focused?.id, id, `${name}: the passage being read has the focused note`);
        assert.ok(Math.abs(focused.top - focused.anchor) <= 6, `${name}: ${id} is level with its text (${Math.round(focused.top - focused.anchor)}px off)`);
        const order = found.notes.map(n => n.top);
        assert.deepEqual(order, [...order].sort((a, b) => a - b), `${name}: notes keep the order of the text`);
        assert.ok(found.tabs.top >= 0 && found.tabs.bottom <= found.height, `${name}: tabs stay reachable`);
      }
    }
  });
}

test('clicking a highlight brings its note level with it without leaving the page', { skip }, async t => {
  const page = await open(t);
  await seed(page);
  await scrollToMark(page, 'h1');
  const address = page.url();
  await page.click('mark[data-highlight-id="h3"]');
  await level(page, 'h3');
  const found = await measure(page);
  const focused = found.notes.find(n => n.focused);
  assert.equal(focused.id, 'h3');
  assert.ok(Math.abs(focused.top - focused.anchor) <= 6);
  assert.equal(page.url(), address);
});

test('discussion is a stacked list, newest first, usable from anywhere in the note', { skip }, async t => {
  const page = await open(t);
  await seed(page);
  await page.evaluate(() => scrollTo({ top: document.body.scrollHeight / 2, behavior: 'instant' }));
  await tab(page, 'discussion');
  const found = await measure(page);
  assert.equal(found.notes.length, 14);
  assert.deepEqual(overlapping(found.notes), []);
  const dates = await page.$$eval('.note-annotation-note time', times => times.map(x => x.dateTime));
  assert.deepEqual(dates, [...dates].sort().reverse());
  assert.ok(found.notes[0].top >= 0 && found.notes[0].top < found.height, 'the newest comment is on screen');
  await page.locator('.note-annotation-note').last().scrollIntoViewIfNeeded();
  const last = await page.locator('.note-annotation-note').last().boundingBox();
  assert.ok(last.y >= 0 && last.y < found.height, 'the oldest comment can be reached');
});

test('the comment button opens a dialog and the comment joins the discussion', { skip }, async t => {
  const page = await open(t);
  await seed(page);
  await page.click('.note-comment-fab');
  assert.equal(await page.$eval('dialog.note-dialog', d => d.open && d.matches(':modal')), true);
  await page.fill('dialog.note-dialog textarea', 'A brand new remark');
  await page.keyboard.press('Control+Enter');
  await page.waitForSelector('dialog.note-dialog', { state: 'detached' });
  assert.equal(await page.getAttribute('.note-annotation-tabs [data-tab="discussion"]', 'aria-selected'), 'true');
  assert.match(await page.locator('.note-annotation-note').first().innerText(), /A brand new remark/);
  await page.click('.note-comment-fab');
  await page.keyboard.press('Escape');
  // The dialog is removed on its `close` event, which follows the key press.
  await page.waitForSelector('dialog.note-dialog', { state: 'detached' });
});

// Select text the way a reader would, then press the offered button.
const selectAcross = (page, body, from, to) => page.evaluate(([scope, a, b]) => {
  const paragraphs = [...document.querySelectorAll(`${scope} p`)]
    .filter(p => p.textContent.length > 120 && !p.querySelector('mark'));
  const point = ([index, offset]) => [paragraphs[index].firstChild, offset];
  const range = document.createRange();
  range.setStart(...point(a));
  range.setEnd(...point(b));
  paragraphs[a[0]].scrollIntoView({ block: 'center' });
  getSelection().removeAllRanges();
  getSelection().addRange(range);
  paragraphs[a[0]].dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
  return range.toString();
}, [body, from, to]);

test('the Reader lists the newest note first, in series order', { skip }, async t => {
  const page = await open(t);
  await page.click('[data-reader-open]');
  await page.waitForSelector('.reader-content .reader-article-body p');
  // Same order as stream-reader.js "newest": date, then series order, then title. Derived from the
  // register so newly published notes do not break the test.
  const [newest] = rows.filter(row => row.status === 'live' && row.source !== 'native')
    .sort((a, b) => b.date.localeCompare(a.date) || (b.series_order || 0) - (a.series_order || 0) || a.title.localeCompare(b.title));
  assert.equal(await page.$eval('[data-reader-note]', picker => picker.value), newest.telegraph_path);
});

test('a highlight over two paragraphs keeps the page intact and survives a reload', { skip }, async t => {
  const page = await open(t);
  const before = await page.$$eval('.stream-article-body *:not(mark)', all => all.length);
  const raw = await selectAcross(page, '.stream-article-body', [12, 20], [13, 30]);
  await page.click('.note-selection-actions button:has-text("Add highlight")');
  await page.waitForSelector('mark[data-highlight-id]');
  assert.equal(await page.$$eval('.stream-article-body *:not(mark)', all => all.length), before);
  await page.reload();
  await page.waitForSelector('mark[data-highlight-id]');
  const marked = await page.$$eval('mark[data-highlight-id]', marks => marks.map(m => m.textContent).join(''));
  assert.equal(marked.replace(/\s/g, ''), raw.replace(/\s/g, ''));
});

test('a selection starting on a space marks the selected words, not an earlier match', { skip }, async t => {
  const page = await open(t);
  const wanted = await page.evaluate(() => {
    const body = document.querySelector('.stream-article-body');
    const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT);
    const seen = []; let node;
    while ((node = walker.nextNode())) {
      for (const match of node.nodeValue.matchAll(/ the /g)) seen.push([node, match.index]);
      if (seen.length > 8) break;
    }
    const [target, at] = seen.at(-1);
    const range = document.createRange(); range.setStart(target, at); range.setEnd(target, at + 5);
    const before = document.createRange(); before.setStart(body, 0); before.setEnd(target, at + 1);
    target.parentElement.scrollIntoView({ block: 'center' });
    getSelection().removeAllRanges(); getSelection().addRange(range);
    document.dispatchEvent(new MouseEvent('mouseup', { bubbles: true }));
    return before.toString().length;
  });
  await page.click('.note-selection-actions button:has-text("Add highlight")');
  await page.waitForSelector('mark[data-highlight-id]');
  const at = await page.evaluate(() => {
    const body = document.querySelector('.stream-article-body');
    const range = document.createRange(); range.setStart(body, 0); range.setEndBefore(body.querySelector('mark[data-highlight-id]'));
    return range.toString().length;
  });
  assert.equal(at, wanted);
});

test('what is saved in the Reader appears on the open note at once', { skip }, async t => {
  const page = await open(t);
  await page.click('[data-reader-open]');
  await page.waitForSelector('.reader-content .reader-article-body p');
  await page.selectOption('[data-reader-note]', note.telegraph_path);
  await page.waitForSelector('.reader-content .reader-article-body p');
  await selectAcross(page, '.reader-content .reader-article-body', [2, 0], [3, 25]);
  await page.click('.reader-highlight-action button:has-text("Add highlight")');
  await page.waitForSelector('.reader-content mark[data-highlight-id]');
  await page.click('[data-reader-selection-comment] button:has-text("Cancel")');
  await page.click('[data-article-comment]');
  await page.fill('[data-article-comment-text]', 'Written in the Reader');
  await page.click('[data-article-comment-save]');
  await page.click('[data-reader-close]');
  await page.waitForSelector('.stream-article-body mark[data-highlight-id]');
  await tab(page, 'discussion');
  assert.match(await page.locator('.note-annotation-rail').innerText(), /Written in the Reader/);
  assert.deepEqual(page.errors, []);
});

test('comments listed in the Reader link to the passage they are about', { skip }, async t => {
  const page = await open(t);
  await seed(page);
  await page.click('[data-reader-open]');
  await page.click('[data-reader-comments]');
  await page.waitForSelector('.reader-comment-highlight-link');
  const links = await page.$$eval('.reader-comment-highlight-link', all => all.map(a => new URL(a.href).search));
  assert.equal(links.length, 5);
  for (const search of links) assert.match(search, /highlight=h[1-5]/);
});

test('a highlight linked from elsewhere opens beside its note', { skip }, async t => {
  const page = await open(t, `${NOTE}`);
  await seed(page);
  await page.goto(`${origin}${NOTE}?annotation=h4`);
  await page.waitForSelector('.note-annotation-note.is-focused[data-highlight-id="h4"]');
  await level(page, 'h4');
  const found = await measure(page);
  const focused = found.notes.find(n => n.focused);
  const seen = JSON.stringify({ focused, height: found.height, scroll: await page.evaluate(() => scrollY) });
  assert.ok(focused.anchor > 0 && focused.anchor < found.height, `the passage is on screen ${seen}`);
  assert.ok(Math.abs(focused.top - focused.anchor) <= 6, `the note is level with it ${seen}`);
});

test('on a phone the notes stack under the article', { skip }, async t => {
  const page = await open(t, NOTE, { width: 390, height: 800 });
  await seed(page);
  const found = await measure(page);
  assert.deepEqual(overlapping(found.notes), []);
  assert.ok(found.overflow <= 1);
  const articleBottom = await page.$eval('.stream-article-body', body => body.getBoundingClientRect().bottom);
  assert.ok(found.notes.every(n => n.top >= articleBottom));
});
