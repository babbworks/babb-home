# Telegraph publishing

The Babb Notes Telegraph account token is on deb at `~/.config/babb-home/telegraph.env`; keep it private and outside Git. Post source, page snapshots and a register are stored in this repository so the site can render articles without a live Telegraph request. `taxonomy.yml` tracks sections and categories across the site. The publisher currently supports Stream and Outstack; each section has a separate Telegraph index recorded in `_data/telegraph/index.json`. The first post in a section creates its index automatically.

Write a plain UTF-8 file with paragraphs, `##` headings, `> ` quotations and `- ` lists. Then inspect it before publication:

```sh
python3 scripts/publishing/telegraph.py post draft.md --title "Title" --excerpt "Short summary" --section stream --category research --tags "topic, another" --dry-run
python3 scripts/publishing/telegraph.py post draft.md --title "Title" --excerpt "Short summary" --section outstack --category editorial --tags "outstack, architecture, security" --dry-run
```

Remove `--dry-run` to publish explicitly. This creates a Telegraph page and saves its register entry, source and snapshot. Publishing updates the shared Telegraph index, so the deployed Notes page can discover the post without a site deployment. Commit and deploy the local snapshots separately for offline fallback. If a network error occurs during creation, check the Telegraph account before retrying: the remote page may have been created even if the response was lost.

```sh
python3 scripts/publishing/telegraph.py edit bn-0123456789ab revised.md
python3 scripts/publishing/telegraph.py snapshot bn-0123456789ab
```

If the index update fails after publication, run `python3 scripts/publishing/telegraph.py index POST_ID` to retry without creating another post. Snapshot without an ID refreshes all posts. The local reader accepts text, headings, lists, quotes and HTTP(S) links; unsupported Telegraph nodes, including images and embeds, are omitted. The publisher currently treats inline Markdown as plain text. Categories are research, making and editorial. Add a taxonomy entry and a Notes page before enabling another section in the publisher.

## Telepatch collection compatibility

The Stream index uses Telepatch's linked-list index, with `byline=plain collection=extra`. Categories, topical tags, `series-creation` and `part-NN` are recorded as index tags. The publisher rebuilds the index from the local register; use this publisher consistently and reconcile any changes made in another Telepatch client before updating it. The original JSON index and pre-tag article snapshots are kept locally for recovery. Table reconstruction is a Babb reader extension; Telegraph displays the marked preformatted fallback. Telepatch-compatible tag and article styling is adapted from Telepatch under its MIT license.

## Stream source inventory and provenance

Run `python3 scripts/publishing/stream-inventory.py /path/to/stream` for a JSON inventory or add `--write _data/telegraph/stream-inventory.json` to refresh the saved copy. It scans the existing `docs`, `spec`, and, if present, `labs` directories without changing them; `docs/labs` is included and deferred. It reports each path, content hash, whether Git tracks it, matching published post IDs, and `published`, `adapted`, `published-source-changed`, `classified-not-published`, `unreviewed`, or `deferred-labs`. `_data/telegraph/stream-dispositions.json` stores the classification and rationale for each assessed source; a classified unpublished file can be supporting data, a link, a held item, or a publication candidate. A tracked flag means tracked in this checkout, not necessarily committed without changes. The checkout revision is not proof that a dirty or untracked file belongs to that revision. Re-run after source or publication changes.

For new posts, use `--source-path` (repository-relative full path), `--source-revision` (actual committed revision), `--source-url` (a stable link to that revision), and `--creator` (evidence-backed attribution; use `AI service unspecified` when the source is known to be AI-created but the service is unknown). Human and collaborative attribution can be recorded in the same field. Uncommitted files must not be attributed to a commit that does not contain their contents. Register entries also store a SHA-256 of the published source. For adaptations pass `--adapted --source-sha256 HASH` using the primary source file hash; the post source has a separate hash. For multiple sources use `--sources sources.json`, a JSON array of objects with `repository`, `path`, `revision`, `url`, and `sha256`; the publisher records and links every source, and the inventory checks each against its current source. List the primary source first. Never imply an adaptation is verbatim. A local session record can substantiate creator attribution without exposing a private transcript; a commit co-author credit is evidence of contribution, not proof of sole authorship. Keep credentials out of the register.

Review documents are verbatim Making posts in the `review` series; use topical tags in addition to `review`. Series IDs are lowercase kebab-case. Give each item a unique series order, even if source filenames repeat a number; retain source names.

## Relationships between notes

Relations are directional, explicit and evidence-backed; tags and series membership never create edges automatically. The source note `derived-from`, `responds-to`, `supersedes`, `tests`, `documents`, or `continues` the target note. Each edge requires two different live post IDs, an HTTPS evidence URL and a specific explanatory note. IDs are stable for the same source/type/target; inverse links are displayed in the reader without creating a second assertion. The registry is `_data/telegraph/relations.json` and is deployed with the site. Examples:

```sh
python3 scripts/publishing/relations.py list --post bn-0123456789ab
python3 scripts/publishing/relations.py add bn-SOURCE responds-to bn-TARGET --evidence-url https://example.org/source --evidence-note 'The source names the target explicitly.'
python3 scripts/publishing/relations.py validate
python3 scripts/publishing/relations.py remove rel-0123456789ab
```

Replace example IDs with actual post IDs. Removal changes the local registry; commit and deploy it. Relation evidence is a human-reviewed assertion, not a claim that the software has verified its meaning. Cross-section links require the reader to resolve the target section before enabling them.

The publisher checks for unregistered live Telegraph index entries before creating a page and before rebuilding the index. It rejects a second live post with the same recorded source path. A network failure after creation remains uncertain: reconcile the account and local register before retrying. The public index is changed immediately; local snapshots and reader changes still need to be committed and deployed. Verify rendered Markdown, particularly tables, formulas, code, and relative links, before publishing.
