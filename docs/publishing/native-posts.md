# Native posts

Native posts are posts whose content lives on this site — a Jekyll page in
this repository — published alongside Telegraph posts in the one Notes
system. A native post is for writing that belongs on the site itself (a
note that references local pages, embeds site visuals, or should never
leave the repository); anything else goes to Telegraph as usual.

## Standard

**One register: `_data/telegraph/posts.json`.** Native posts are rows in
the same register as Telegraph posts — not a second register. Every
consumer (Notes page, reader JS, nav Categories dropdown, publisher,
relations) already reads this one file; a second register would split
listing, search, relations, and dedup.

Rejected alternatives:

- Jekyll `_posts/` (`site.posts`): a separate collection with
  date-filename conventions that the Notes system does not read. It would
  need a merge layer and a second source of truth for listing.
- A `_data/telegraph/native/` register: the same split in miniature — two
  lists to merge and dedup everywhere instead of one.
- The old `_data/notes.yml` system: deleted; do not use it.

## Row format

A native row carries the same fields as a Telegraph row (`id`, `title`,
`excerpt`, `section`, `category`, `tags`, `date`, `status`), plus:

- `"source": "native"` — this is how a native post is identified. Rows
  without a `source` field are Telegraph posts (all rows written before
  this standard predate the field; treat a missing `source` as
  `"telegraph"`).
- `"local_url": "/standards/<section>/notes/<slug>/"` — the rendered
  page on this site. No `telegraph_path` / `telegraph_url`.
- `"source_path"`: the repo-relative Markdown source, and
  `"source_sha256"`: its SHA-256 — the same provenance a Telegraph row
  carries for its source file.

## Content location

The post itself is a Jekyll page at `standards/<section>/notes/<slug>.md`
with `layout: post`, rendered at the `local_url` above. The page is the
content; the register row is the listing entry. Keep the two in sync: the
row's `title`, `excerpt`, `date`, `category`, and `tags` must match the
page's front matter.

## How the Notes page merges the two lists

One combined list, sorted by `date` descending (ties broken by `id`
ascending). Native and Telegraph rows are indistinguishable in the
listing except for where a card points: a native card links to its
`local_url`; a Telegraph card opens the reader at `#<telegraph_path>`.
Tags, series, and category groupings apply to both identically — they all
draw from `docs/publishing/taxonomy.yml`.

**Dedup rule:** by `id`. A post has exactly one live row. The register
must reject a second live row with the same `id` or the same source path
(native `source_path` or Telegraph `telegraph_path`) — the same rule the
publisher already enforces for Telegraph source paths.

## When a native post is later published to Telegraph

It **becomes a Telegraph row**: the native row is replaced in place by a
Telegraph row with the **same `id`**, keeping `title`, `excerpt`,
`section`, `category`, `tags`, `date`, and `series`. The row gains
`telegraph_path` / `telegraph_url`, `source` flips to `"telegraph"`, and
`local_url` is kept on the row as provenance. The native Jekyll page
becomes a redirect to the Notes reader
(`/standards/<section>/notes/#<telegraph_path>`), so the old URL keeps
working. The post is never two live rows at once, and the link runs both
ways: row → `local_url` (where it lived), old native URL → reader.

## Follow-ups (not part of this standard)

- The Notes listing and reader cards must resolve `source: "native"` rows
  to `local_url` instead of `#<telegraph_path>` (small change in
  `standards/stream/notes/index.html` and `assets/js/stream-notes.js`).
- The publisher (`scripts/publishing/telegraph.py`) needs a way to
  register a native post, or rows are added by hand and validated.
- Native posts use the same taxonomy as Telegraph posts; no taxonomy
  change is needed for the first native post.
