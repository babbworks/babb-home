// Run: node --test scripts/tests/test_logic_chain.mjs
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import test from 'node:test';

const { groups, chain, search, route, address } = createRequire(import.meta.url)('../../assets/js/logic-chain.js');

const element = (id, section, from = [], kind = 'math') => ({ id, section, section_title: section.toUpperCase(), from, kind });
// In chain order, as the build writes them: every element after what it builds on.
const elements = [
  element('root', 'b'),
  element('mid', 'a', ['root']),
  element('side', 'b', ['root']),
  element('leaf', 'a', ['mid', 'side']),
  element('about-mid', 'a', ['mid'], 'question'),
  element('about-side', 'b', ['side'], 'question'),
  element('alone', 'c'),
];
const ids = list => list.map(item => item.id);

test('groups follow the order sections first appear in the chain', () => {
  const result = groups(elements);
  assert.deepEqual(result.map(group => group.title), ['B', 'A', 'C']);
  assert.deepEqual(ids(result[0].elements), ['root', 'side', 'about-side']);
});

test('a chain holds everything that leads to an entry and everything it supports', () => {
  const result = chain(elements, 'mid');
  assert.deepEqual(ids(result.ancestors), ['root']);
  assert.equal(result.focus.id, 'mid');
  assert.deepEqual(ids(result.supports), ['leaf']);
  assert.deepEqual(ids(result.questions), ['about-mid']);
});

test('ancestors are transitive, unique and in chain order', () => {
  assert.deepEqual(ids(chain(elements, 'leaf').ancestors), ['root', 'mid', 'side']);
});

test('a primitive has no ancestors and questions are listed apart', () => {
  const result = chain(elements, 'root');
  assert.deepEqual(result.ancestors, []);
  assert.deepEqual(ids(result.supports), ['mid', 'side', 'leaf']);
  assert.deepEqual(ids(result.questions), ['about-mid', 'about-side']);
});

test('the chain of a question leads to what it is about and supports nothing', () => {
  const result = chain(elements, 'about-side');
  assert.deepEqual(ids(result.ancestors), ['root', 'side']);
  assert.deepEqual(result.supports, []);
  assert.deepEqual(result.questions, []);
});

test('an unknown id gives no chain', () => assert.equal(chain(elements, 'missing'), null));

test('a chain says which entries are direct', () => {
  const result = chain(elements, 'leaf');
  assert.deepEqual([...result.direct].sort(), ['mid', 'side']);
  assert.deepEqual([...chain(elements, 'root').direct].sort(), ['mid', 'side']);
});

const text = [
  { id: 'a', name: 'State as a fold', section_title: 'The relativity of data', kind: 'math', before: '<p>Any <em>state</em> a reader&rsquo;s view needs:</p>', html: '<div>\\[S = \\mathrm{fold}(L)\\]</div>', after: '' },
  { id: 'b', name: 'Who witnesses the chain?', section_title: 'Integrity', kind: 'question', before: '', html: '<p>Signing seals &amp; publishing values.</p>', after: '' },
];

test('search matches every word across name, section, context and maths', () => {
  const find = query => [...search(text, query)];
  assert.deepEqual(find('fold'), ['a']);
  assert.deepEqual(find('  STATE relativity '), ['a']);
  assert.deepEqual(find('seals & publishing'), ['b']);
  assert.deepEqual(find("reader's view"), ['a']);
  assert.deepEqual(find('fold seals'), []);
});

test('search ignores markup and an empty query selects nothing to filter', () => {
  assert.deepEqual([...search(text, 'div')], []);
  assert.equal(search(text, '   '), null);
});

test('an address names the viewer, an entry or a chain', () => {
  assert.deepEqual(route('#logic'), { view: 'list', id: null });
  assert.deepEqual(route('#logic=a-b'), { view: 'list', id: 'a-b' });
  assert.deepEqual(route('#chain=a-b'), { view: 'chain', id: 'a-b' });
  assert.equal(route('#relativity-of-data'), null);
  assert.equal(route('#logical-section'), null);
  assert.equal(route(''), null);
  assert.equal(address('list', null), '#logic');
  assert.equal(address('list', 'a-b'), '#logic=a-b');
  assert.equal(address('chain', 'a-b'), '#chain=a-b');
});

const built = process.env.BABB_SITE
  ? new URL(`file://${process.env.BABB_SITE.replace(/\/$/, '')}/standards/stream/logic.json`)
  : new URL('../../_site/standards/stream/logic.json', import.meta.url);
test('the built Stream chains reach back to the two primitives', { skip: !existsSync(built) }, () => {
  const real = JSON.parse(readFileSync(built, 'utf8')).elements;
  const primitives = new Set(real.filter(item => !item.from.length).map(item => item.id));
  assert.equal(groups(real).reduce((sum, group) => sum + group.elements.length, 0), real.length);
  for (const item of real) {
    const { ancestors } = chain(real, item.id);
    assert.ok(primitives.has(item.id) || ancestors.some(ancestor => primitives.has(ancestor.id)), item.id);
  }
});
