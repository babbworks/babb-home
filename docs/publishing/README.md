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

If the index update fails after publication, run `python3 scripts/publishing/telegraph.py index POST_ID` to retry without creating another post. Snapshot without an ID refreshes all posts. The local reader accepts text, headings, lists, quotes and HTTP(S) links; unsupported Telegraph nodes, including embeds, are omitted. Images are published as Telegraph img nodes (see Images); the local reader renders them (https: sources only, lazy-loaded). The publisher currently treats inline Markdown as plain text. Categories are research, making and editorial. Add a taxonomy entry and a Notes page before enabling another section in the publisher.

## Images in Telegraph

Markdown images map to Telegraph `img` nodes with absolute URLs, in
document order at block level: a standalone image becomes an `img` node
where it appears, and an inline image moves to just after its paragraph.
Alt text is not carried — Telegraph `img` nodes have no alt field — and
images inside tables are not carried (tables travel as marked text).

The site copy is canonical. A relative image path resolves against
`assets/telegraph/<post-id>/<basename>` and is referenced as
`https://www.babb.tel/assets/telegraph/<post-id>/<basename>`; place the
file there (distinct file names only — only the base name is kept) and
deploy it so the link resolves. Absolute `http(s)` image URLs pass
through unchanged; site-absolute paths (`/assets/…`) resolve against
`https://www.babb.tel`; `data:` URLs are refused. The 62,000-byte JSON
limit check runs on the final node JSON including `img` nodes, and the
verbatim hash check is on the source file, not the converted nodes, so
images affect neither check's input beyond the size they add.

A new post's id only exists after creation, so `post` with relative
images runs in two steps inside one run: create the page without them,
then edit it with the resolved URLs. If a site copy is missing at that
point the run warns with its path — add the file and deploy; the
Telegraph page already links to it. `edit` resolves against the post's
known id. A dry run cannot resolve relative images (no id exists yet)
and refuses with a preview command instead of guessing a URL.

Preview the conversion without any live call (needs the `markdown`
package the publisher already depends on):

```sh
python3 -c "import sys, json; sys.path.insert(0, 'scripts/publishing'); import telegraph; md = open('draft.md').read(); print(json.dumps([n for n in telegraph.nodes(md, post_id='bn-0123456789ab') if isinstance(n, dict) and n.get('tag') == 'img'], indent=2))"
```

Reader change (done in this PR, in `assets/js/stream-notes.js`): the
reader's allowed-tags set includes `img`, and `render()` handles it
after the `a` branch — it creates the element, sets `src` only if it
parses as an `https:` URL, sets `loading="lazy"` and an empty `alt`,
appends it, and continues. That is the whole change; no other reader
behaviour moved.

## Publication queue

`_data/telegraph/queue.json` holds posts proposed for publication; it
ships empty (`{"items": [], "version": 1}`). One documented example row
lives in `_data/telegraph/queue.example.json` — copy its shape, never its
values. Never seed the queue from inventory files without an owner
decision. Each row carries `id`, `title`, `excerpt`, `section`,
`category`, `tags`, `series`/`series_order`, `source_path`,
`source_revision`, `source_sha256`, `creator`, and `status`, plus
`approver`/`approved_at` once approved and `post_id`/`published_at`
once published. Statuses run `draft` → `queued` → `approved` →
`published`, with `held` for anything paused.

Only Morgen or a named delegate may approve a row. The code records the
approver's name and the approval time; it cannot verify who typed the
name, so approval is a recorded owner act, not an enforced identity
check.

```sh
python3 scripts/publishing/telegraph.py queue list
python3 scripts/publishing/telegraph.py queue approve q-20261129-01 --approver Morgen
python3 scripts/publishing/telegraph.py queue hold q-20261129-01 --note 'Waiting on the source revision.'
python3 scripts/publishing/telegraph.py post draft.md --from-queue q-20261129-01 --dry-run
```

`post --from-queue <id>` loads the row, refuses with a non-zero exit
unless its status is `approved`, and otherwise fills any option the
command line did not give (title, excerpt, section, category, tags,
series, creator, source fields) — command-line flags win over the row.
After a successful post the row is marked `published` with its post id
and publish time; that marking happens once the page is created and the
register saved, before the index update, so a failed index update still
leaves an accurate queue row (retry the index with `index POST_ID`).

## Telepatch collection compatibility

The Stream index uses Telepatch's linked-list index, with `byline=plain collection=extra`. Categories, topical tags, `series-creation` and `part-NN` are recorded as index tags. The publisher rebuilds the index from the local register; use this publisher consistently and reconcile any changes made in another Telepatch client before updating it. The original JSON index and pre-tag article snapshots are kept locally for recovery. Table reconstruction is a Babb reader extension; Telegraph displays the marked preformatted fallback. Telepatch-compatible tag and article styling is adapted from Telepatch under its MIT license.

## Stream source inventory and provenance

The Stream source inventory and its dispositions are owned by `babbworks/stream`, in `design/inventory.json` and `design/dispositions.json`; this repository keeps no copy. From a Stream checkout, run `python3 design/tools/stream-inventory.py . --register /path/to/babb-home/_data/telegraph/posts.json` (or set `BABB_HOME`), adding `--write design/inventory.json` to refresh the saved file. It lists every tracked file outside `design/` with its content hash, matching published post IDs, and `published`, `adapted`, `published-source-changed`, `classified-not-published`, `unreviewed`, or `deferred-labs` (`labs/` and `docs/labs/`). `design/dispositions.json` stores the classification and rationale for each assessed source; a classified unpublished file can be supporting data, a link, a held item, or a publication candidate. Re-run after source or publication changes.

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
