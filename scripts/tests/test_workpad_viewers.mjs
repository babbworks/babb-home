// Run: node --test scripts/tests/test_workpad_viewers.mjs
// Workpad content arrives in share links and browser storage. It must reach the
// page as text, never as markup.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const page = name => readFileSync(new URL(`../../workpads/webapp-plain-jane/${name}`, import.meta.url), 'utf8');
const inlineScript = html => [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].at(-1)[1];

// A stand-in document that records every piece of markup the page writes.
function run(name, { search, storage = {} }) {
  const markup = [];
  const elements = new Map();
  const listeners = {};
  const element = id => {
    const item = {
      id, style: {}, value: '', textContent: '', children: [], handlers: {},
      classList: { add() {}, remove() {} },
      set innerHTML(html) { markup.push(String(html)); },
      appendChild(child) { this.children.push(child); },
      addEventListener(event, handler) { this.handlers[event] = handler; },
    };
    return item;
  };
  const byId = id => elements.get(id) ?? elements.set(id, element(id)).get(id);
  const context = {
    URL, URLSearchParams, TextEncoder, TextDecoder, JSON, Date, Math, String, Array, encodeURIComponent, decodeURIComponent,
    btoa, atob, setTimeout, console: { log() {}, error() {}, warn() {} }, alert() {},
    window: { location: { search, href: `https://example.invalid/${name}${search}` } },
    localStorage: { getItem: key => storage[key] ?? null, setItem() {} },
    document: { getElementById: byId, createElement: () => element(''), addEventListener: (event, handler) => { listeners[event] = handler; } },
    html2canvas: () => ({ then() { return { catch() {} }; } }),
    LZString: {}, fflate: {}, pako: {}, navigator: {},
  };
  vm.runInNewContext(inlineScript(page(name)), context);
  listeners.DOMContentLoaded?.();
  byId('download-btn').handlers.click?.();
  return markup.join('\n');
}

const hostile = field => `<img src=x onerror=alert(1) data-field="${field}">`;
const shown = field => `&lt;img src=x onerror=alert(1) data-field=&quot;${field}&quot;&gt;`;

function assertText(markup, fields) {
  assert.ok(!markup.includes('<img'), 'content was written as markup');
  for (const field of fields) assert.ok(markup.includes(shown(field)), `${field} is missing or unescaped`);
}

const link = (method, data) => `?m=${encodeURIComponent(method)}&d=${encodeURIComponent(data)}`;

test('a share link cannot add markup through any workpad field', () => {
  const data = {
    title: hostile('title'), date: hostile('date'), time: hostile('time'), location: hostile('location'),
    details: hostile('details'), story: hostile('story'), actions: [{ title: hostile('action'), notes: hostile('notes') }],
  };
  assertText(run('viewer.html', { search: link('raw', JSON.stringify(data)) }),
    ['title', 'date', 'time', 'location', 'details', 'story', 'action', 'notes']);
});

test('a share link cannot add markup through the error message', () => {
  assertText(run('viewer.html', { search: link(hostile('method'), 'x') }), ['method']);
});

test('ordinary punctuation still reads as written', () => {
  const data = { title: 'Smith & Sons', actions: [{ title: "Fit the 3\" pipe", notes: "it's < 5 m" }] };
  const markup = run('viewer.html', { search: link('raw', JSON.stringify(data)) });
  assert.ok(markup.includes('Smith &amp; Sons'));
  assert.ok(markup.includes('Fit the 3&quot; pipe'));
  assert.ok(markup.includes('it&#39;s &lt; 5 m'));
});

test('a stored workpad cannot add markup to its own view or export', () => {
  const pad = {
    process: hostile('process'), date: hostile('date'), meetingTime: hostile('time'), location: hostile('location'),
    details: hostile('details'), story: hostile('story'), actions: [{ title: hostile('action'), notes: hostile('notes') }],
  };
  assertText(run('workpad-view.html', { search: '?id=0', storage: { workpads: JSON.stringify([pad]) } }),
    ['process', 'date', 'time', 'location', 'details', 'story', 'action', 'notes']);
});
