# Babb Home CLI

`scripts/babb-home` is the repository-local editor for product and standard section pages and their Elsewhere links. It has no external dependencies.

List section routes and see which ones have source files:

```sh
scripts/babb-home section list
scripts/babb-home section list stream
```

Open a section's source in `$EDITOR`. If the section is currently generated from the catalogue, this creates a source page that overrides the generated page:

```sh
EDITOR="cursor --wait" scripts/babb-home section open stream design
```

Section status and navigation dots share the catalogue status. The first phrase before `·` appears as the status line above section titles. Standards use a blue base dot and products use green; `research`, `draft`, or `unreleased` adds red, while development or work-in-progress adds yellow. Update the catalogue through the CLI so both the page labels and dots follow the same status:

```sh
scripts/babb-home status show stream
scripts/babb-home status set stream --value "In Development · unreleased"
```

Set shared links. The repository URL is displayed as a README link to the repository root, which follows GitHub's current default branch:

```sh
scripts/babb-home elsewhere set stream \
  --repo https://github.com/babbworks/stream \
  --website https://example.org \
  --x babbworks \
  --instagram babbworks
```

Add links to every subsection with the `common` scope, or add a subsection-only link. These appear after the shared repository, website, and social links. If `--label` is omitted, the link is labeled `Link`.

```sh
scripts/babb-home elsewhere add stream common \
  --key launch --label "Stream overview" --url https://example.org/stream
scripts/babb-home elsewhere add stream design \
  --key demo --label "Interactive demo" --url https://example.org/demo --kind interactive
scripts/babb-home elsewhere show stream
scripts/babb-home elsewhere remove stream common launch
scripts/babb-home elsewhere remove stream design demo
```

Elsewhere configuration is stored in `_data/elsewhere.json`; shared repo, website, X and Instagram links appear first. Optional links can be grouped under `common` (visible on every subsection) or a section name. A divider separates those links from the shared links. Long labels are clipped and faded inside the menu. Existing catalogue `code_url` and external non-GitHub `docs_url` values provide repository and website defaults when an explicit Elsewhere value is absent.

## Agent guidance

Every invocation of `scripts/babb-home` prints a one-line banner to `stderr` pointing at the authoritative content pattern. Suppress it with `--quiet` / `-q` when you want clean output for a pipe:

```sh
scripts/babb-home brief works start       # files, state and the full Start-page content pattern
scripts/babb-home brief --block overview  # one block's contract
scripts/babb-home --quiet section list    # suppress the banner
```

`scripts/babb-home brief <id> start` prints the single source of truth for Start-page structure: the block sequence, the claim hierarchy (big / major / minor), the anti-patterns, the sourcing rule, and the reading-section post-type taxonomy. It reads `_data/start_schema.json`; if the schema changes, the guide changes with it. **Do not duplicate the pattern into prose here or into Start pages themselves** — reference the guide instead.

## Start-page authoring, in short

1. Create the skeleton: `scripts/babb-home start scaffold <catalog_id>`. For an existing page, commit it first, then add `--replace`.
2. Read the rules: `scripts/babb-home brief <id> start`.
3. Fill each block from the subject repository's default branch and replace every `TODO`. Delete optional blocks that do not fit.
4. Build, view the page, and open each link.

## Universal section header

Every product and standard with section pages has a Labs tab, in both the new and the older subnav. Its page is `<path>/labs/` unless the entry sets `labs_path`.

A catalogue entry with `section_layout: catalog-section` gets the section header and subnav on its generated pages. Scaffolding a Start page sets this. Hand-written pages choose it with `layout: catalog-section`. The tab list lives in `_includes/catalog-section-nav.html`; `_plugins/generate_catalog_sections.rb` and `sections_for` in the CLI must match it.

Section status copy is rendered from `_data/catalog.yml` by `_includes/catalog-kicker.html`; generated section placeholders and CLI-scaffolded Start pages use the same include. The sysbar derives its secondary dot from that same `status` value.

Reference pages: `standards/stream/index.html` and `standards/works/index.html`.

### Light sections

Small tools do not need the full tab set. Add `sections:` to the catalogue entry with the tabs to keep, comma-separated; Start is always present. Point a tab at an outside page with its `*_path` key (an absolute URL works), and nothing is generated for it. The plugin, the subnav and `sections_for` all honour `sections:`.

```yaml
  - id: mach
    section_layout: catalog-section
    sections: code, docs
    name: mach
    family: product
    path: /products/mach/
    code_path: https://github.com/babbworks/mach
    docs_path: https://github.com/babbworks/mach/blob/HEAD/docs/COMMANDS.md
```

Design and Handbook tabs need no page code of their own: a Design page is front matter plus `{% include design-page.html %}` over `_data/design/<id>.json` and `_design/<id>/*.md`; a Handbook page is front matter plus `{% include handbook-page.html %}` over `_data/handbook/<id>.json` (check it with `scripts/babb-home handbook check <id>`). The global Explore menu lists every catalogue entry by family, so a new entry appears there without edits.

A new section is then: the catalogue entry, `scripts/babb-home start scaffold <id>`, and the Start blocks filled from the subject repository's default branch. The optional framing block can be dropped. Reference light sections: `products/mach/index.html` and `products/machine-flows/index.html`. Notes need the section added to `_data/telegraph/taxonomy.json` and the hardcoded section lists in `scripts/publishing/telegraph.py` before anything is posted.

## Start here: brief

`brief` is what to point an agent at before it changes anything.

```sh
scripts/babb-home brief                    # the commands and the content owned elsewhere
scripts/babb-home brief stream             # status, owning repository, revision of the copies, pages
scripts/babb-home brief stream design      # the same, plus that page's rules and index
```

`guide` is the older form and still works.

## Content owned by another repository

`_data/sources.json` names each source repository, its default branch, the checkout to read and which files it owns. Stream's Design files and visuals are owned by `babbworks/stream`; the files here are copies. Edit them in that repository, commit and push, then pull them in:

```sh
scripts/babb-home sync stream             # copy and build, then record the revision
scripts/babb-home sync stream --check     # report copies that differ; writes nothing
scripts/babb-home sync stream --preview   # copy unpublished work to look at locally; do not commit it
```

The checkout is `$STREAM_REPO` or `~/make/stream`. Without `--preview` the command refuses a checkout that is on another branch, has uncommitted changes or is not level with `origin/main`. Add another source by adding an entry to `_data/sources.json`.

## Standards Design pages

A Design page is one continuous page assembled from `_data/design/<id>.json` and one Markdown file per section in `_design/<id>/`. For a standard with a source repository (Stream), those two are copies and the originals are `design/<id>.json` and `design/<id>/` there. The index records order, version (`v1`, `adopted`, none), state (`open`, `proposed`, none), the basis for those labels, sources, the review record and the version's document bundle.

```sh
scripts/babb-home brief stream design     # source files, state, anatomy, voice, labels, element marks, review rules, index and elements
scripts/babb-home design scaffold stream  # create missing section files (in the source checkout, if any) and the page; never overwrites
```

Review is manual: the owner works through a section with an agent, using the index. A section reaches the live site only when its entry has `published: true`.

### Previewing unreviewed sections

```sh
scripts/preview.sh
```

Open the URL printed by the script (normally <http://127.0.0.1:8743/>). It builds the preview on startup, watches source files and refreshes the browser after Jekyll rebuilds. Keep the command running in a terminal; press `Ctrl-C` to stop it. If the preferred port is occupied, the script picks the next free port and prints its URL. Set `BABHOME_PREVIEW_PORT` to choose a starting port.

If the page still looks stale after a rebuild, hard-refresh the browser with `Ctrl-Shift-R` to bypass its cache.

### Elements and the ∑ viewer

Marked pieces of a section (maths, logic, grammar, definitions, open questions) are collected by `_plugins/design_pages.rb` into `/standards/<id>/logic.json` and shown by the ∑ control in the subnav, ordered by `data-from`. The viewer lists one line per entry grouped by section; **Chain** shows what leads to an entry and what it supports, marking direct links (`assets/js/logic-chain.js`). Search covers names, section titles, context and maths source. Any entry or chain has a shareable address on the standard's pages: `#logic`, `#logic=<element-id>` or `#chain=<element-id>`. Element ids are therefore public links: avoid renaming them. A published element may only build on published ones, so publish a section together with what it builds on; the build names the missing reference.

### Checks

```sh
bundle exec ruby scripts/tests/test_logic_elements.rb
node --test scripts/tests/test_logic_chain.mjs
python3 -m unittest scripts/tests/test_design.py   # after building both variants
python3 -m unittest scripts/tests/test_sources.py  # source sync, CLI paths and visual links
```

Maths uses KaTeX, vendored in `assets/katex/` (version and package hash in `assets/katex/VERSION`) and loaded only by the Design page and the viewer.

## Handbook pages

A Handbook provides practical, source-linked instructions and distinguishes current behavior from proposals. `_data/handbook_schema.json` is the authoring contract printed by the brief: it defines the guided layout, supported blocks, evidence and review rules. The Stream page uses site-authored structured content in `_data/handbook/stream.json`, rendered by `standards/stream/handbook/index.html`; the cited implementation and design sources remain owned by the Stream repository. Each section records an audience, task, standing and sources. Code examples record `tested` or `untested`; tested examples include the scope and evidence of the test. Stable section IDs are the anchors used by the contents and starting paths.

```sh
scripts/babb-home brief stream handbook   # content location, authoring rules and section IDs
scripts/babb-home handbook check stream   # validate structure, anchors and declared sources
scripts/babb-home handbook sources stream # compare cited files against the recorded revision
scripts/babb-home handbook links stream   # optionally check external HTTPS links over the network
scripts/babb-home handbook open stream    # edit the JSON in $EDITOR
```

Fetch the source repository before comparing it. `sources` verifies declared files existed at the recorded revision and reports all changed paths with affected section IDs, including local uncommitted changes; it reports only what is present in the local checkout. Review the differences and verify examples before updating `source_revision`. The optional `links` command reports HTTP 404/410 as broken and access, rate-limit and network failures as unverified. A passing link check does not prove a claim. Copy buttons appear on code examples when the browser's clipboard API is available.

The Pages workflow validates the contract, renders the site, checks local Handbook links and anchors, and exercises the page at desktop and mobile widths with Playwright. It checks focusability, code scrolling, copy controls and starting-path navigation. These checks do not judge whether an explanation is accurate or whether a visual layout is effective; an agent should still inspect source evidence and review the rendered page.
