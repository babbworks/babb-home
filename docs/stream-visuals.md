# Stream visuals

The Visuals link in Stream's section navigation opens a catalogue of individual visual pages. Each page offers fullscreen for the visual; when the browser cannot enter native fullscreen it uses a window-sized view. `_data/stream_visuals.json` records each item's title, kind, source and status. Kernel and overview diagrams are Mermaid source, rendered with the pinned Mermaid 11.4.1 distribution under `assets/mermaid/` (MIT license included). The design-source snapshot is `babbworks/stream` revision `3fd0deb1cd649d9d08b620669a21a5c72b250f38`; historical proposed architectures are not presented as the current implemented kernel.

The two canvas mock-ups are converted into static HTML from their declared component data because their original canvas runtime is not in the Stream repository. The four self-contained lab files are copied unchanged and retain their experimental status. `unfolding-the-kernel.html` is a local HTML export of the referenced Claude infographic, not an independent implementation or a replacement for the source design.

To regenerate the repository-derived pages and assets on deb, install Python Beautiful Soup if needed, check out the pinned Stream revision, then run:

```sh
python3 scripts/publishing/build-stream-visuals.py
```

The script refuses a different Stream revision until the new source has been reviewed. The local infographic export and vendored Mermaid are managed separately. Review generated page IDs and remove retired pages deliberately when changing the catalogue; the script does not delete existing files.
