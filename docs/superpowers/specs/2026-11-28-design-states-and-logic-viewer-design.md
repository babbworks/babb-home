# Element states, version bundles and the logic and mathematics viewer: design

Date: 2026-11-28. Status: awaiting owner approval. Extends `2026-11-28-standards-design-pages-design.md`; where they differ, this document wins.

Items marked **(owner)** were stated or chosen by the owner. **(proposed)** were proposed in discussion. **(builder call)** were filled in while writing; check these.

## Intent

A reader of a standard should be able to tell what belongs to a version, what is being worked on and where to take part, and to follow the standard's logic and mathematics from its primitives **(owner)**.

## States and versions

Two separate facts describe an element. Today one `standing` value carries both.

### Version

Which version or draft the element belongs to, if any.

| Value | Label | Meaning |
|---|---|---|
| `v1` | In v1 | Part of version 1 |
| `v1`, current is later | v1 ⟶ | Introduced in v1 and still holds in the current version **(proposed)** |
| `adopted` with a name | Adopted draft | A named working draft, adopted and not frozen |
| none | (no label) | Not part of a version |

Each standard names its current version. For Stream it is v1, taken to follow the kernel descriptor's version **(builder call)**, so no arrow shows yet.

### State

| Value | Label | Meaning **(owner)** |
|---|---|---|
| `open` | Open | Under study and research |
| `proposed` | Proposed | Work has temporarily completed or paused while commenting happens |
| none | (no label) | Not currently being worked on or commented on **(builder call)** |

- An element can be in a version and also `open` (re-studied) or `proposed` (a change out for comment).
- An element in no version must be `open` or `proposed` **(builder call)**.
- Only the owner changes a version or a state. No file in the repository confirms them today, so each section carries a **basis**: either a source file with the quoted line, or "owner's call" **(proposed)**. Hovering or focusing a label shows it.
- Replaced material stays visible, marked Superseded.

### Taking part

An `open` or `proposed` element may name:
- `issue`: a GitHub issue in the standard's repository. It renders as **Discuss on GitHub** **(owner)**;
- `notes`: published note ids, rendered as links. The publication inventory (`_data/telegraph/stream-inventory.json`) maps source files to notes, so an agent can suggest them.

Nothing renders when a field is absent. Stream's repository has no issues today. Creating and reconciling issues is later work **(owner)**.

## Version bundles

The index lists each version's documents so that a later view can show a bundle beside the open and proposed elements **(owner: prepare for this)**. That view is not built now.

```json
"current": "v1",
"versions": [{ "id": "v1", "label": "Version 1",
  "documents": [{ "path": "spec/kernel.descriptor", "role": "critical" }] }]
```

Proposed Stream v1 bundle, for the owner to correct:

| Role | Documents |
|---|---|
| Critical | `spec/kernel.descriptor`, `spec/conformance/`, `spec/loom/LOOM-PACK-FORMAT.md`, `spec/loom/LOOM-RUN-FORM.md`, `packs/` |
| Supporting | `README.md`, `docs/overview/`, `docs/creation/analysis/` |

## Proposed Stream assignments

The new definitions are about work in progress, which the sources mostly do not state. Confirm or change each.

| # | Section | Version | State |
|---|---|---|---|
| 1 | The starting inquiry | v1 | |
| 2 | One log | v1 | |
| 3 | The relativity of data | none | proposed |
| 4 | The kernel and its identity | v1 | |
| 5 | The entry and its grammar | v1 | |
| 6 | Verbs and phases | v1 | |
| 7 | Authority, the Register and packs | v1 | |
| 8 | The Books | v1 | |
| 9 | Integrity, replay and verification | v1 | |
| 10 | Text, wire and the compact header | adopted: header draft v0.1 | open |
| 11 | People and agents | none | proposed |
| 12 | The unfolding kernel | none | open |
| 13 | Relations and the matrix | none | open |
| 14 | Loom | none | proposed |
| 15 | Persistent questions | none | open |

Subsections under "Open questions" are `open`. Subsections already marked "In v1" keep that.

## Elements

An element is a marked piece of a section **(owner: approach B)**. Kinds: `math`, `logic`, `grammar`, `definition`, `question` **(owner for the set; `logic` covers rules and derivations)**.

The author marks it with one line under the block; the section file stays the only place it is written.

```
$$
S = \mathrm{fold}(\mathrm{step},\ S_0,\ L)
$$
{: #eq-fold data-kind="math" data-name="The fold" data-from="eq-append"}
```

| Attribute | Required | Meaning |
|---|---|---|
| id | yes | Local anchor; the page prefixes the section id |
| `data-kind` | yes | One of the five kinds |
| `data-name` | yes | Short name shown in the viewer |
| `data-from` | no | Ids this builds on, comma separated; none means a primitive |
| `data-version`, `data-state`, `data-issue`, `data-notes` | no | Override or add to the section's values |

`question` elements are headings under "Open questions". A definition is a marked paragraph; a grammar element is a marked code block.

An element inherits its section's version and state unless its own mark says otherwise. `data-from` names an id in the same section directly, and one in another section as `<section-id>-<id>`; it may only name elements in published sections **(builder call)**.

## The viewer

- A **∑** control follows Labs in the subnav, on every section page of a standard that has elements **(owner)**.
- It opens a full-window viewer titled with the standard's logic and mathematics, the framing for grammar, definitions and open questions too **(owner)**.
- Entries are ordered from primitives: every element appears after everything it builds on, ties in page order. Each shows its name, kind, version and state, the element itself, its context, "builds on" links, and **go to section**.
- Context is the paragraph before the element, plus the paragraph after when it begins "where" **(proposed)**. Definitions and questions show their own text.
- Maths elements with no mark are listed last under **not yet placed**, so nothing is hidden **(proposed)**.
- Filters by kind. Choosing "builds on" moves to that entry. Escape closes and returns focus.
- Equations link to anchors on content pages. Notes pages are excluded **(owner)**.

## Build

A Jekyll plugin reads each standard's published section files, collects elements and writes `/standards/<id>/logic.json`. The page's subsection labels, the viewer and the later bundle view read from the same collection **(builder call)**. The viewer fetches it, and loads the vendored KaTeX, only when opened.

The build fails, naming the file, on: a duplicate id; an unknown id in `data-from`; a cycle; an unknown kind, version or state; an element in no version with no state.

Unpublished sections contribute nothing.

## CLI and review

`scripts/babb-home guide design` gains the state definitions and element marks. `guide design <id>` lists elements per section with version, state, issue and notes. Review stays manual.

## Approaches considered for the chain

| | Approach | Gains | Costs |
|---|---|---|---|
| A | Extract only, page order | No authoring | No order from primitives |
| **B (chosen)** | Mark each element with what it builds on | Order travels with the text | One line per element, checked in review |
| C | A separate registry | Flexible | Drifts from the text |

## Out of scope

The bundle view page; creating or syncing GitHub issues; Start pages and Notes; other standards; product pages.

## Done means

- Both published sections are marked, and the viewer orders them from primitives with no unplaced maths.
- Each build failure above is covered by a test.
- Labels show version and state separately, with basis on hover and focus; a test element with an issue shows the discussion link.
- The viewer works by keyboard, at phone width, with no third-party requests.
- Existing checks still pass.

## Left to the builder

Visual styling, label colours, the filter control, and how the viewer remembers its position.
