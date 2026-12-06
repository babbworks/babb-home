# Global Labs resource

Babb Home owns the global Lab directory, its shared website presentation, and
the review gate for browser-executable artifacts. Each product or standard
repository remains the authoritative home for its working Lab records. The
directory is generated from those repositories by their Babb Home sync
builders; generated pages must not be edited by hand.

## What a Lab record contains

The shared record shape follows Stream's tested Lab lifecycle: `lab.json`, a
readable `README.md`, agent guidance, changed files or in-place paths,
artifacts, recorded evidence, dated notes, and append-only status. A Lab names
its question and exact base commit. Stream's `design/tools/record.py` is the
reference implementation for creating working copies, capturing changes,
recording test evidence, engagement, validation, and freezing. Other projects
may use their own authoring workflow, provided it writes this portable record
shape. Babb Home reads records and never writes back to a source repository.

Babb Home adds the collection context and reading experience: one global
directory at `/labs/`, grouped by product or standard; complete per-Lab pages
with materials, exhibits, evidence, status, and source links; curated links to
the product or standard; and SHA-256 review of executable artifacts before
copying them to the site.

## Register a product or standard

Add its source checkout to `_data/sources.json`. The entry must name the
repository, default branch, checkout environment variable and path. Add a
`labs` list of Lab IDs, then set `lab_root` (a single directory under the repo)
and:

```json
"lab_collection": {
  "id": "workwarrior",
  "name": "WorkWarrior",
  "kind": "product",
  "summary": "Experiments and investigations around WorkWarrior.",
  "design_url": "/workwarrior/",
  "legacy_root": ""
}
```

Register `scripts/publishing/build-lab-pages.py` in that source's `builders`.
The collection ID must be lowercase kebab-case and match a Babb Home catalog
ID so Lab pages use that product or standard's site navigation. A standard may
link `design_url` to its design index; a product may link it to its product
home. Keep `legacy_root` empty for a new collection. Existing Stream routes
are preserved as redirects to the global `/labs/stream/<lab-id>/` pages.

Before sync, make sure the source checkout is clean and at its registered
default branch. `scripts/babb-home sync <source>` runs the page builder and
checks its output. For executable files in `artifacts/`, read and record the
exact file hash with `scripts/babb-home review <source> --approve <path>`;
changed files need review again. Never approve an artifact by relying only on
its generated summary.

## Ownership boundary

Project and standard repos own the original records and their history. Babb
Home owns collection metadata, the global directory, rendered copies, and
website-specific review decisions. The global site may expose only Labs that
the source registry selects, and sync refuses artifacts whose review hash is
missing or stale. Research, evidence, or artifacts that are not ready for the
public site must stay out of the selected public collection.
