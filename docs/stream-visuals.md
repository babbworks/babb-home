# Stream visuals

The Visuals link in Stream's section navigation opens a catalogue of individual visual pages. Each page offers fullscreen for the visual; when the browser cannot enter native fullscreen it uses a window-sized view. `_data/stream_visuals.json` records each item's title, kind, source and status. Kernel and overview diagrams are Mermaid source, rendered with the pinned Mermaid 11.4.1 distribution under `assets/mermaid/` (MIT license included). Historical proposed architectures are not presented as the current implemented kernel.

The two canvas mock-ups are converted into static HTML from their declared component data because their original canvas runtime is not in the Stream repository. The four self-contained experiments are copied unchanged and listed under Stream Labs, with fullscreen and preview controls. Their previous Visuals URLs redirect to their Labs pages. `unfolding-the-kernel.html` is a local HTML export of the referenced Claude infographic, not an independent implementation or a replacement for the source design.

Source links point at the file on the Stream repository's default branch, so they always show its current content. The files displayed on the site are copies built from that repository. To refresh them on deb (needs Node and Python Beautiful Soup), update the Stream checkout to its default branch, then run:

```sh
scripts/babb-home sync stream           # copy the Design files and rebuild the visuals
scripts/babb-home sync stream --check   # report copies that no longer match; writes nothing
```

The command refuses a checkout that is behind, on another branch or has uncommitted changes, and any source file reached through a symbolic link. The mock-ups' data comes from running their own scripts with Node, so each script's hash is listed under `reviewed_scripts` in `_data/sources.json`; when a script changes, the sync stops until someone has read it and updated the hash. The revision it read is recorded in `_data/source_revisions.json`. The local infographic export and vendored Mermaid are managed separately. Review generated page IDs and remove retired pages deliberately when changing the catalogue; the build does not delete existing files.
