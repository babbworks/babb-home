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
