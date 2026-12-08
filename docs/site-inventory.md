# Site inventory: legacy material and retained site copies

Recorded 2026-12-05 from a full build of `fix/workwarrior-note-formatting`; updated 2026-12-06.
"Inbound" counts links from other built pages (outside the item itself).
Owner rule (2026-12-06): no duplicate copies in the repo. Exact or superseded duplicates and
empty junk files were removed on 2026-12-06 (listed under "Removed"); git history keeps them.
Everything else stays until the owner reviews it.

Regenerate the numbers with a build and `python3 scripts/tests/test_site_links.py _site --report`.

## 1. Internal files that were being published

Repository tooling and notes that Jekyll copied to the live site. They are now in
`_config.yml` `exclude:` (kept in the repo, no longer served). None had inbound links.

| Path | What it is |
| --- | --- |
| `scripts/` | Authoring and test scripts (37 files were served) |
| `babb-new` | Ruby content scaffolder for the old dispatch/places system |
| `content-creation.md` | Authoring guide for dispatches, Worlds and Places |
| `package.json`, `package-lock.json` | npm manifest for the browser tests (Playwright) |

`node_modules/` was committed (3,467 files, Dexie and its dependencies, which nothing on
the site loads). Untracked and ignored on 2026-12-06; `npm ci` installs Playwright for tests.

## 2. Older site material: candidates for removal after review

Published, but from the pre-redesign site.

| URL | Source | Inbound | Notes |
| --- | --- | ---: | --- |
| `/2026/06/12/what-is-*.html` | `_posts/2026-06-1*-what-is-*.md` | 11 | "What is X" explainers; three link to `/updates/what-is-*/` (missing) |
| `/2026/06/18/ecosystem-as-a-service.html` | `_posts/` | — | Same series |
| `/releases/<product>/2026/04/25/*` | `_posts/2026-04-25-*-v01.markdown` | 8 | v0.1 release notes; each links to a `/<product>/releases/` page that does not exist |
| `/documentation/` | `documentation/` | 1 | Old link hub (from `/workpads/`); the only way in to `/flow/` and `/clark/` |
| `/pdfs/` | `pdfs/` | 0 | |
| `/about/` | `about/` | 345 | **Live** — in the main nav. Listed only because the page dates from 2026-06; review its copy |

Already excluded from the build, kept for reference: `imported-pages/` (54 files),
`pages/{Company,Geographies,Protocols,Releases,Specs,Standards,Tests,Tools}/`,
`_drafts/`, `docs/`.

## 3. Copies of former standalone product and standards sites: retain

**Owner rule (2026-12-08): never remove the old standalone sites.** These are retained copies of sites that used to stand alone. Keep them; review only
whether each copy should stay *published*.

| URL | Source | Inbound | Origin and state |
| --- | --- | ---: | --- |
| `/bitpads/` | `bitpads/` | 14 | Copy of bitpads.org, re-skinned with the Babb shell (PR #65). The BitPads **Site** tab. The only copy |
| `/app/basics/`, `/basics-app/` | `app/basics/`, `pages/basics.md` | 0 | BASICS standalone page, in a full-frame wrapper |
| `/app/bitpads/`, `/bitpads-app/`, `/bitledger-app/` | `app/bitpads/`, `pages/bitpadsdotorg.md`, `pages/bitpadsbitledger.md` | 0 | Older BitLedger + BitPads protocol site (a different, earlier site from `/bitpads/`). `index.html` and `BitLedger + BitPads - Protocol Site.html` are two versions of it |
| `/app/compound/`, `/flow/` | `app/compound/`, `pages/compound.md` | 1 | Works Compound flow diagram |
| `/app/workpads/`, `/workpads-app/` | `app/workpads/`, `pages/workpads.md` | 0 | Workpads draft WP-DRAFT-01 |
| `/app/works-standard/`, `/works-app/` | `app/works-standard/`, `pages/works.md` | 0 | Works-Standard protocol page |
| `/app/workwarrior/`, `/workwarrior-app/` | `app/workwarrior/`, `pages/workwarrior.md` | 0 | Workwarrior draft WW-DRAFT-04 |
| `/basics/` | `basics/` | 18 | BASICS standard page; linked from the homepage and the BitPads copy. Live |

Recommendations for the review:

- `/app/bitpads/` and the `*-app` frame pages: older standalone sites with no inbound links; decide whether they stay published.

## Removed 2026-12-06 (duplicates and junk; recover from git history if needed)

| Path | Why |
| --- | --- |
| `bitpadsdotorg/` (18 files) | Older copy of `bitpads/`; page bodies identical, only the old site header and menu differed. 0 inbound links |
| `app/app/` (9 files) | Byte-identical copy of `app/` |
| `app/bitpads/bitpads/` (2 files) | Copy of `app/bitpads/` (index without front matter; protocol page identical) |
| `_posts/2026-06-13-what-is-zako copy.md` | Byte-identical copy of the ZAKO post |
| `cname` | Same content as `CNAME` |
| `104.18.32.47:https`, `172.64.151.40:https` | Empty files from a mistyped shell command |
| `- MANAGEMENT/` (10 of 11 files) | Empty placeholders from 2025-07. The eleventh, `Top Pages` (an outline of the old top navigation), moved to `docs/legacy/top-pages-outline-2025-07.md` for review |

## Removed 2026-12-08 (old-design pages, owner request; recover from git history)

| Path | Why |
| --- | --- |
| `/places/`, `/dispatch/`, `/clark/`, `feed/telemetry.json` | Old design or blank. `/feed.xml` is the live feed and stays; so do the `/dispatches/` redirects to Notes |
| `/worlds/` | Linked only by the Places demo and a Workpads block of the same era, removed with it |
| `/updates/`, `/categories/*` | Linked only by old posts; the posts stay and now link to Notes and their product pages |
| Layouts `place`, `world`, `updates`, `newspaper`, `home` | No page uses them any more |

The `clark-report` submodule pointer stays: it is the only record of where that standalone site lived.
