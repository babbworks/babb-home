# Standards Design pages: design

Date: 2026-11-28. Status: approved by the owner. Scope: the template for a standard's Design page, and its first use for Stream.

Items marked **(owner)** were stated or chosen by the owner. Items marked **(proposed)** were proposed and accepted in discussion. Items marked **(builder call)** were filled in while writing this document; check these.

## Intent

Each standard gets a long, sequential Design page that walks a reader from genesis and fundamentals into major elements and critical aspects **(owner)**.

Readers **(owner)**:
- the most demanding developers and engineers;
- internal staff and supporters who are working to understand these topics and to keep up with changes and proposed directions.

The subject is architecture, considerations, the mathematics involved and the persistent questions, with exact routes still open. For Stream, the Rust implementation is a version 1 attempt, not the definition of the standard **(owner)**.

The project is active, so the page must be updateable. Review is the owner's manual work with an AI agent, using a per-standard index of what each section draws on **(owner)**.

## Goals

- One continuous page that reads in order, with a contents rail **(owner: approach A)**.
- Every section tells a reader what standing its ideas have **(proposed)**.
- Every section opens in plain language, then goes to full technical depth **(proposed)**.
- Open questions are first-class: the problem, candidate routes, trade-offs **(proposed)**.
- Returning readers can see what changed and when **(proposed)**.
- Updating one topic means editing one section file and its index entry.
- Other standards can reuse the template with their own outline.

## Non-goals

- Product Design pages. They will have a different voice and are a later piece of work **(owner)**.
- Design pages for standards other than Stream, for now **(owner)**.
- Automated staleness checks, automated change detection, or a decisions file **(owner)**.
- A copy of the repository documentation. The page selects and synthesises, and links to sources for depth.
- A retelling of the chronological history. Stream's Notes series "How Stream Was Created" keeps that, reversals included **(proposed)**.

## Anti-goals

The page has failed, even if it builds, if:
- a proposal reads as though the implementation does it;
- an agent has changed a section's standing without the owner deciding it;
- the mathematics is paraphrased into vagueness, or copied wrongly;
- staff cannot tell from the section openings what each part is about and why it matters;
- an engineer finds marketing language where an argument should be.

## Approaches considered

| | Approach | Gains | Costs |
|---|---|---|---|
| **A (chosen)** | One continuous page, one Markdown file per section, ordered by an index | Sequential read; small, contained reviews | Some site plumbing; a long page |
| B | A page per chapter plus an overview | Easy to link and revisit a topic | Breaks the walk from genesis onward |
| C | One hand-written HTML page, like Start, plus an index | Least setup | Every update edits a large file; index drifts |

## Constraints

- Site: `babb-home`, Jekyll. A push to `master` publishes live, so nothing is pushed or committed without the owner asking.
- The worktree is shared with another active agent. Re-read files before editing, and keep changes to the new files and the smallest possible edits elsewhere.
- The route `/standards/<id>/design/` already exists as a generated placeholder. A source file at that path replaces it.
- Pages use the `catalog-section` header and subnav.
- GitHub links point to the repository root or `/blob/HEAD/<path>`, unless the owner names a branch.
- Sources are the subject repository's default branch only. `docs/` in `babb-home` is excluded from the site build, so section files must not live there.
- The site has no mathematics rendering today.

## The design

### Files

| File | Holds |
|---|---|
| `_data/design/<id>.json` (JSON so the CLI can read it; changed during planning) | The index: order, titles, standing, review record, sources, changes |
| `_design/<id>/<section-id>.md` | One section's prose |
| `standards/<id>/design/index.html` | Front matter plus the shared design include |
| `_layouts/design.html` (or the `catalog-section` layout with an include) | Contents rail, "what changed", section assembly **(builder call)** |
| `_data/design_schema.json` | Section anatomy, standing values, voice and review rules, read by the CLI |

How Jekyll loads the Markdown (a non-output collection or another method) is the builder's choice, provided each section stays one Markdown file **(builder call)**.

### The index

```yaml
repo: https://github.com/babbworks/stream
sections:
  - id: entry-grammar
    title: The entry and its grammar
    part: elements        # genesis | fundamentals | elements | critical | open
    standing: v1          # v1 | adopted | proposed | open
    published: true       # false keeps the section off the page while it is drafted
    reviewed: 2026-11-28
    commit: 3fd0deb       # repository state the section was last reviewed against
    sources:
      - spec/kernel.descriptor
      - docs/overview/stream-overview.md
    changes:
      - date: 2026-11-28
        note: First version.
```

The index is the only place order, standing, sources and review records are written. Section files contain prose only **(builder call)**.

### Standing

| Value | Reader sees | Means |
|---|---|---|
| `v1` | In v1 | Implemented in the current implementation |
| `adopted` | Adopted draft | A working draft the repository calls adopted, not frozen |
| `proposed` | Proposed | A candidate, not adopted |
| `open` | Open | A question without a chosen route |

A section has one standing. Where a subsection differs, its heading carries its own label. Only the owner changes a standing. Replaced ideas stay on the page, labelled "Superseded" with a link to what replaced them **(builder call on the mechanism)**.

### Section anatomy

In this order:
1. Number, title, standing label. Numbers are used because the sections are a sequence.
2. **In plain terms:** two to four sentences, no unexplained terms: what this is and why it matters.
3. **The argument:** the technical narrative, with definitions, equations, assumptions, examples and trade-offs. Aim for 600 to 1,500 words; depth decides, not the target **(builder call)**.
4. **Open questions:** each with the problem, candidate routes and their trade-offs. Omit only when there are none.
5. **Sources:** linked files, with "reviewed <date> against <commit>".

### Page

```
Design · Stream
What changed:  28 Nov · The entry and its grammar · First version.
┌ Contents ───────────┐  5  The entry and its grammar            [In v1]
│ Genesis             │     In plain terms: …
│  1 The inquiry      │     Narrative, grammar, mathematics …
│ Fundamentals        │     Open questions …
│  2 …                │     Sources · reviewed 28 Nov against 3fd0deb
└─────────────────────┘
```

- The rail stays in view on wide screens and collapses to a contents control on narrow ones.
- Every section and subsection has a stable anchor, taken from its id.
- "What changed" lists the newest index changes, each linking to its section.

### Voice for standards

- Write for someone who will test the claims. State assumptions, derive results, show the mathematics, name costs and failure cases.
- Say which statements are definitions, which are derived, which are tested and which are hypotheses.
- Cite the v1 implementation as evidence of one attempt. Do not let it set the limits of the architecture.
- Keep the source's own terms, and define each at first use.
- No promotional language, and no invented examples presented as real.
- Equations and grammar are copied exactly and checked against the source.

### Mathematics

Render TeX on Design pages only, with a self-hosted library and no third-party requests at page load. KaTeX is the suggested choice **(builder call)**. Downloading it needs the owner's approval at build time. Wide equations scroll within their own block on narrow screens.

### CLI

- `scripts/babb-home guide design` prints the anatomy, standing values, voice rules and the review procedure.
- `scripts/babb-home guide design <id>` also prints that standard's index: each section's file, standing, review commit and sources, so an agent can be pointed at it.
- `scripts/babb-home design scaffold <id>` creates empty section files for index entries that lack one, and the page file. It never overwrites.

The CLI prints information. It does not judge whether a section is out of date.

### Review procedure (printed by the guide)

1. Pick a section. Read its index entry and prose.
2. Compare each source between the recorded commit and the current default branch.
3. Look for new files that bear on the section. This is judgment, helped by the agent.
4. Report to the owner: what changed, what in the prose is now wrong or missing, and any suggested change of standing.
5. After the owner decides, edit the section, update `reviewed`, `commit`, `sources`, and add a dated change note.

## Proposed Stream outline

This is a content decision for the owner: approve, reorder, merge or cut. Standing values are first guesses from the sources and need confirming during writing. Paths are under `docs/` unless they start with `spec/`.

| # | Part | Section | Standing | Main sources |
|---|---|---|---|---|
| 1 | Genesis | The starting inquiry: logs, acts and cost | v1 | `creation/analysis/01`–`03` |
| 2 | Fundamentals | One log: acts, views as folds, caches | v1 | `overview/stream-overview.md`, `creation/analysis/14` |
| 3 | Fundamentals | The relativity of data: postulates, formula, tests | proposed | `overview/the-relativity-of-data.md`, `creation/analysis/11`, `13` |
| 4 | Elements | The kernel and its identity | v1 | `spec/kernel.descriptor` |
| 5 | Elements | The entry and its grammar | v1 | `spec/kernel.descriptor`, `overview/stream-overview.md` |
| 6 | Elements | Verbs and phases | v1 | `creation/analysis/04`, `08`, `10` |
| 7 | Elements | Authority, the Register and packs | v1 | `overview/stream-overview.md`, `spec/loom/LOOM-PACK-FORMAT.md` |
| 8 | Elements | The Books: conservation, capacity, attribution | v1 | `creation/analysis/12`, `overview/the-log-and-the-books.md` |
| 9 | Critical | Integrity, replay and verification | v1 | `spec/kernel.descriptor`, `spec/conformance/README.md` |
| 10 | Critical | Text, wire and the compact header | adopted | `compact-header/`, `spec/loom/LOOM-RUN-FORM.md`, `creation/analysis/09`, `labs/` |
| 11 | Critical | People and agents recording work | proposed | `creation/review/14`, `creation/analysis/17` |
| 12 | Open | The unfolding kernel: a seed that acquires vocabulary | proposed | `overview/current-design-vision.md`, `creation/review/15`, `16-foundational-design-synthesis.md`, `18` |
| 13 | Open | Relations, the 128 positions and the matrix | proposed | `kernel-model/DIGEST.md`, `creation/review/19` |
| 14 | Open | Building applications: Loom | proposed | `loom/LOOM-DESIGN-v0.1.md` |
| 15 | Open | Persistent questions | open | `overview/stream-overview.md` (open decisions), `creation/review/17`, `labs/v0.2-exploration.md` |

Mixed sections (10 especially) label their proposed subsections individually.

A standard with little recorded history may omit the genesis part.

## Order of work

1. Plumbing: index, layout, rail, standing labels, mathematics, CLI, schema.
2. Two pilot sections, chosen to stress the template: 5 (grammar) and 3 (mathematics). Owner reviews voice and depth.
3. Remaining sections in outline order, in reviewable batches. Sections with `published: false` are left off the page, and visible numbers count published sections only, while anchors stay tied to ids **(builder call)**.

## Done means

- The site builds without warnings.
- Contents rail, anchors, standing labels and "what changed" work at wide and phone widths.
- Equations render with no third-party requests.
- Every source link opens a file on the default branch.
- Every claim in a published section traces to a listed source.
- The CLI prints the guide and the index.
- The owner has read and accepted each published section.

## Left to the builder

Styling within the site's existing visual language, the Jekyll loading mechanism, the narrow-screen contents control, how superseded material is marked, and test scripts.
