# Standards Design Pages Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** A reusable Design page for standards, with Stream's two pilot sections published.

**Architecture:** A JSON index per standard orders and describes sections; each section is one Markdown file in a non-output Jekyll collection; one include assembles the page on the `catalog-section` layout. KaTeX is vendored and loaded only by that include.

**Tech Stack:** Jekyll 4.4 / kramdown 2.4, Liquid, plain JS, KaTeX, Python 3 stdlib.

**Spec:** `docs/superpowers/specs/2026-11-28-standards-design-pages-design.md`

## Global Constraints

- No commit or push unless the owner asks. The worktree is shared with another agent: re-read before editing.
- Standings: `v1`, `adopted`, `proposed`, `open`. Parts: `genesis`, `fundamentals`, `elements`, `critical`, `open`.
- GitHub links: `/blob/HEAD/<path>`, `/tree/HEAD/<path>` for folders.
- No third-party requests from the Design page. CLI is Python stdlib only.
- Prose traces to files on the subject repository's default branch.
- Index is JSON, not YAML (changed from the spec so the CLI can read it).

## Review Focus

- A section file with the same subheading as another: anchors must stay unique.
- An unpublished or file-less section: absent from page and rail, never an empty shell.
- A wide equation or table on a phone: scrolls inside its block, page does not.
- Maths containing `_`, `|` or `\\`: survives Markdown and renders without KaTeX errors.
- `design scaffold` run twice: existing prose untouched.

## Review procedure for execution

Self-review at the end (no subagents were requested).

---

### Task 1: Tests
**Files:** Create `scripts/tests/test_design.py` (unittest; reads `_site` after a build).
- [ ] Assert: index valid (unique ids, allowed part/standing, published ⇒ file with `{: .plain}`); sources exist at `origin/main` of `$STREAM_REPO`; built page has each published `id="<id>"`, no unpublished ones, unique ids, no `$$`, no external `src=`/stylesheet in the design block; CLI guide, listing and no-overwrite scaffold.
- [ ] Run `python3 -m unittest scripts/tests/test_design.py`. Expected: FAIL (no index).

### Task 2: Data and CLI
**Files:** Create `_data/design/stream.json` (15 sections; 3 and 5 `published: true`), `_data/design_schema.json`; modify `scripts/babb-home.py`.
**Produces:** index keys `repo, sections[]{id,title,part,standing,published,reviewed,commit,sources[],changes[]{date,note}}`; `guide design [id]`; `design scaffold <id>`.
- [ ] Implement; run the CLI and index tests. Expected: PASS.

### Task 3: Page
**Files:** Create `_includes/design-page.html`, `assets/js/design-page.js`, `assets/katex/` (js, css, auto-render, woff2, LICENSE), `standards/stream/design/index.html`; modify `_config.yml` (collection `design`, `output: false`), `assets/css/babb-redesign.css` (append).
**Consumes:** index from Task 2. Section files `_design/stream/<id>.md`; heading ids prefixed `<id>-`.
- [ ] Download KaTeX from the npm registry, verify its integrity hash.
- [ ] Implement contents rail, "what changed", standing labels, sources line.

### Task 4: Pilot sections
**Files:** Create `_design/stream/relativity-of-data.md`, `_design/stream/entry-grammar.md`.
- [ ] Write from sources; check each grammar claim against the kernel crate by running it.
- [ ] Build; all tests PASS.

### Task 5: Verify and document
**Files:** Modify `docs/babb-home-cli.md`.
- [ ] Browser: maths renders with zero `.katex-error`, wide and 390 px, no page overflow, anchors work.
- [ ] Start pages and subnav still build without warnings.
