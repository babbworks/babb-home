# Element states, logic viewer and remaining Stream sections: plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans.

**Goal:** Build the approved states/bundles/viewer design and write the 13 remaining Stream Design sections.

**Architecture:** The index gains `version`, `state`, `basis` and version bundles. A Jekyll plugin reads section Markdown through the kramdown tree, validates element marks, publishes `logic.json` and exposes one Liquid filter for labels. A dialog viewer reads that JSON.

**Spec:** `docs/superpowers/specs/2026-11-28-design-states-and-logic-viewer-design.md`

## Global Constraints

- No commit or push. New sections stay `published: false`; `_config.preview.yml` shows them in `_preview/` only.
- Versions: `v1`, `adopted`, none. States: `open`, `proposed`, none. No version requires a state.
- Kinds: `math`, `logic`, `grammar`, `definition`, `question`.
- Sources: Stream default branch at the recorded commit. Proposals are never described as implemented.
- No third-party requests. CLI is Python stdlib only.

## Review Focus

- A `data-from` cycle or typo: the build fails naming the file.
- An element pointing at an unpublished section: fails in the public build, not silently dropped.
- A viewer opened on a phone with wide equations: entries scroll, the page does not.
- A section with no elements: the page builds and the viewer omits it.
- A basis quote that drifts from its source: the test fails.

### Task 1: Element collection (test first)
**Files:** `scripts/tests/test_logic_elements.rb`, `_plugins/lib/logic_elements.rb`.
**Produces:** `LogicElements.collect(sections) -> [element]` ordered from primitives; raises `LogicElements::Invalid`. `LogicElements.decorate(html, section) -> html`.

### Task 2: Index, schema, CLI
**Files:** `_data/design/stream.json`, `_data/design_schema.json`, `scripts/babb-home.py`, `scripts/tests/test_design.py`.

### Task 3: Plugin, page, viewer, preview
**Files:** `_plugins/design_pages.rb`, `_includes/design-page.html`, `_includes/catalog-section-nav.html`, `_layouts/catalog-section.html`, `assets/js/logic-viewer.js`, `assets/css/babb-redesign.css`, `_config.preview.yml`, `.gitignore`.

### Task 4: Mark the two pilot sections
No unplaced maths; all tests pass.

### Task 5: Write sections in batches, building after each
A: 1, 2, 4. B: 6, 7, 8, 9. C: 10, 11, 14. D: 12, 13, 15.

### Task 6: Verify
Tests, browser at wide and phone widths, viewer by keyboard, self-review of claims against sources, update `docs/babb-home-cli.md`.
