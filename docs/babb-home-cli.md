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
scripts/babb-home guide                   # full Start-page content pattern
scripts/babb-home guide --block overview  # one block's contract
scripts/babb-home --quiet section list    # suppress the banner
```

`scripts/babb-home guide` is the single source of truth for Start-page structure: the block sequence, the claim hierarchy (big / major / minor), the anti-patterns, the sourcing rule, and the reading-section post-type taxonomy. It reads `_data/start_schema.json`; if the schema changes, the guide changes with it. **Do not duplicate the pattern into prose here or into Start pages themselves** — reference the guide instead.

## Start-page authoring, in short

1. Create the skeleton: `scripts/babb-home start scaffold <catalog_id>`. For an existing page, commit it first, then add `--replace`.
2. Read the rules: `scripts/babb-home guide`.
3. Fill each block from the subject repository's default branch and replace every `TODO`. Delete optional blocks that do not fit.
4. Build, view the page, and open each link.

## Universal section header

Every product and standard with section pages has a Labs tab, in both the new and the older subnav. Its page is `<path>/labs/` unless the entry sets `labs_path`.

A catalogue entry with `section_layout: catalog-section` gets the section header and subnav on its generated pages. Scaffolding a Start page sets this. Hand-written pages choose it with `layout: catalog-section`. The tab list lives in `_includes/catalog-section-nav.html`; `_plugins/generate_catalog_sections.rb` and `sections_for` in the CLI must match it.

Section status copy is rendered from `_data/catalog.yml` by `_includes/catalog-kicker.html`; generated section placeholders and CLI-scaffolded Start pages use the same include. The sysbar derives its secondary dot from that same `status` value.

Reference pages: `standards/stream/index.html` and `standards/works/index.html`.
