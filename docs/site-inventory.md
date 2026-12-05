# Site inventory: legacy material and retained site copies

Recorded 2026-12-05 from a full build of `fix/workwarrior-note-formatting`.
"Inbound" counts links from other built pages (outside the item itself).
Nothing listed here has been deleted. Removal needs an owner review; until then
every item stays in the repository.

Regenerate the numbers with a build and `python3 scripts/tests/test_site_links.py _site --report`.

## 1. Internal files that were being published

Repository tooling and notes that Jekyll copied to the live site. They are now in
`_config.yml` `exclude:` (kept in the repo, no longer served). None had inbound links.

| Path | What it is |
| --- | --- |
| `scripts/` | Authoring and test scripts (37 files were served) |
| `babb-new` | Ruby content scaffolder for the old dispatch/places system |
| `content-creation.md` | Authoring guide for dispatches, Worlds and Places |
| `- MANAGEMENT/` | 11 empty placeholder files from 2025-07 |
| `package.json`, `package-lock.json` | npm manifests (Playwright for tests, Dexie for the Workpads demo) |
| `104.18.32.47:https`, `172.64.151.40:https` | Empty files, created by a mistyped shell command |
| `cname` | Lowercase duplicate of `CNAME` |

Also noted: `node_modules/` is committed (3,467 files). Jekyll excludes it by default,
but `npm ci` rewrites it locally. Decide whether to untrack it (the Workpads demo may
read Dexie from it; check before removing).

## 2. Older site material: candidates for removal after review

Published and reachable, but from the pre-redesign site. Most of the broken links the
link check tolerates come from here (see `scripts/tests/site_links_known.txt`).

| URL | Source | Inbound | Notes |
| --- | --- | ---: | --- |
| `/places/`, `/places/hamilton-steel-mill/` | `places/`, `_places/hamilton-steel-mill.html` | 0 | Demo "Place" page; 20 broken links to angles, dailies, people and other places that were never built |
| `/worlds/` | `worlds/` | 2 | Linked from the Places demo and `/products/workpads/` |
| `/updates/` | `pages/updates.md` | 16 | Old posts index; links to `/updates/email/` (missing) |
| `/2026/06/12/what-is-*.html` | `_posts/2026-06-1*-what-is-*.md` | 11 | "What is X" explainers; three link to `/updates/what-is-*/` (missing). `_posts/2026-06-13-what-is-zako copy.md` is an accidental duplicate |
| `/2026/06/18/ecosystem-as-a-service.html` | `_posts/` | — | Same series |
| `/releases/<product>/2026/04/25/*` | `_posts/2026-04-25-*-v01.markdown` | 8 | v0.1 release notes; each links to a `/<product>/releases/` page that does not exist |
| `/categories/*` | `_plugins/generate_categories.rb` | 5 | Category pages for the old posts |
| `/dispatch/`, `/dispatches/` | `dispatch/`, `dispatches/` | 0 | Superseded by Notes |
| `/documentation/` | `documentation/` | 1 | Old link hub (from `/workpads/`); the only way in to `/flow/` and `/clark/` |
| `/feed/` | `feed/` | 0 | Old feed page; `/feed.xml` is the live feed |
| `/pdfs/` | `pdfs/` | 0 | |
| `/about/` | `about/` | 345 | **Live** — in the main nav. Listed only because the page dates from 2026-06; review its copy |

Already excluded from the build, kept for reference: `imported-pages/` (54 files),
`pages/{Company,Geographies,Protocols,Releases,Specs,Standards,Tests,Tools}/`,
`_drafts/`, `docs/`.

## 3. Copies of former standalone product and standards sites: retain

These are retained copies of sites that used to stand alone. Keep them; review only
whether each copy should stay *published*.

| URL | Source | Inbound | Origin and state |
| --- | --- | ---: | --- |
| `/bitpads/` | `bitpads/` | 14 | Copy of bitpads.org, re-skinned with the Babb shell (PR #65). The BitPads **Site** tab. Canonical copy |
| `/bitpadsdotorg/` | `bitpadsdotorg/` | 0 | Earlier copy of the same site (converted from a submodule 2026-05-10). Pages differ from `/bitpads/`; carries its own `CNAME` (bitpads.org) and README |
| `/app/basics/`, `/basics-app/` | `app/basics/`, `pages/basics.md` | 0 | BASICS standalone page, in a full-frame wrapper |
| `/app/bitpads/`, `/bitpads-app/`, `/bitledger-app/` | `app/bitpads/`, `pages/bitpadsdotorg.md`, `pages/bitpadsbitledger.md` | 0 | BitLedger + BitPads protocol site. `app/bitpads/bitpads/` is a nested duplicate |
| `/app/compound/`, `/flow/` | `app/compound/`, `pages/compound.md` | 1 | Works Compound flow diagram |
| `/app/workpads/`, `/workpads-app/` | `app/workpads/`, `pages/workpads.md` | 0 | Workpads draft WP-DRAFT-01 |
| `/app/works-standard/`, `/works-app/` | `app/works-standard/`, `pages/works.md` | 0 | Works-Standard protocol page |
| `/app/workwarrior/`, `/workwarrior-app/` | `app/workwarrior/`, `pages/workwarrior.md` | 0 | Workwarrior draft WW-DRAFT-04 |
| `/app/app/*` | `app/app/` | 0 | **Byte-identical duplicate** of `app/*` (excluding itself) |
| `/basics/` | `basics/` | 18 | BASICS standard page; linked from the homepage and the BitPads copy. Live |
| `/clark/` | `pages/clark-report.md` | 1 | Full-frame wrapper for `/clark-report/index.html`, which is **empty**: `clark-report` is a git submodule entry with no `.gitmodules`, so nothing is checked out and `/clark/` shows a blank frame |

Recommendations for the review:

- `clark-report`: restore it as a real submodule (add `.gitmodules`) or copy its files in, as was done for `bitpadsdotorg`. Until then `/clark/` is blank.
- `app/app/`: a duplicate with no inbound links; the first candidate to remove.
- `bitpadsdotorg/` and `/bitpads-app/`: superseded by `/bitpads/`; keep the files, consider excluding them from the build.
