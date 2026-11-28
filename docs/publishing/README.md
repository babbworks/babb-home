# Telegraph publishing

The Babb Notes Telegraph account token is on deb at `~/.config/babb-home/telegraph.env`; keep it private and outside Git. Post source, page snapshots and a register are stored in this repository so the site can render articles without a live Telegraph request. `taxonomy.yml` tracks sections and categories across the site.

Write a plain UTF-8 file with paragraphs, `##` headings, `> ` quotations and `- ` lists. Then inspect it before publication:

```sh
python3 scripts/publishing/telegraph.py post draft.md --title "Title" --excerpt "Short summary" --section stream --category research --tags "topic, another" --dry-run
```

Remove `--dry-run` to publish explicitly. This creates a Telegraph page and saves its register entry, source and snapshot. Publishing updates the shared Telegraph index, so the deployed Notes page can discover the post without a site deployment. Commit and deploy the local snapshots separately for offline fallback. If a network error occurs during creation, check the Telegraph account before retrying: the remote page may have been created even if the response was lost.

```sh
python3 scripts/publishing/telegraph.py edit bn-0123456789ab revised.md
python3 scripts/publishing/telegraph.py snapshot bn-0123456789ab
```

If the index update fails after publication, run `python3 scripts/publishing/telegraph.py index POST_ID` to retry without creating another post. Snapshot without an ID refreshes all posts. The local reader accepts text, headings, lists, quotes and HTTP(S) links; unsupported Telegraph nodes, including images and embeds, are omitted. The publisher currently treats inline Markdown as plain text. Stream categories are research, making and editorial. Expand the taxonomy and publisher section choices together as other sections adopt the workflow.

## Telepatch collection compatibility

The Stream index uses Telepatch's linked-list index, with `byline=plain collection=extra`. Categories, topical tags, `series-creation` and `part-NN` are recorded as index tags. The publisher rebuilds the index from the local register; use this publisher consistently and reconcile any changes made in another Telepatch client before updating it. The original JSON index and pre-tag article snapshots are kept locally for recovery. Table reconstruction is a Babb reader extension; Telegraph displays the marked preformatted fallback. Telepatch-compatible tag and article styling is adapted from Telepatch under its MIT license.
