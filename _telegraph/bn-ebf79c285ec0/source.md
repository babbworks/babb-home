# Publishing a filtered tier with mach publish

The machine-flows folder holds more than should be shared widely. `mach publish` is how a shareable layer is produced from it: selected by a manifest, scanned, previewed, and written only on apply. It never runs git. This note sets out how it works, from the command reference and the machine-flows design notes.

## A tier is a projection

A tier (personal, organization or public) is a filtered projection of the whole tree, described by a line-based manifest with include, exclude, map, scan, deny and allow lines. A path is in a tier only if its manifest says so.

```sh
mach publish --tier NAME
mach publish --tier NAME --apply
```

## Preview, scan, compare

The preview selects the files, scans them and compares the result with the last export. The scan always looks for secrets; it also looks for machine paths, ticket keys and denied names when the manifest asks. Secret values are masked in the report.

`--apply` writes the export folder and refuses while any finding is open. It never exports symlinks, `.git`, `.env` files, keys, tokens or credential-looking names.

## No git, on purpose

`mach publish` never runs git. You review the export folder, then commit and push by hand. Publishing stays a decision a person makes, not a side effect of a command.

## A features index

Instead of a manifest, `--features` reads a features index with the columns feature, paths, tiers, status and note. A row is exported for a tier only when it names that tier and its status is `ready`; every other row is held back.

## Allowlists and generic rewrites

The machine-flows design note on public exports gives the reasoning. A reliable public export starts from an empty destination and selects only reviewed files, so new local files stay private until someone deliberately adds them. When a useful document contains local details, write a separate generic version, publish that, and keep the original in its own tier.

Treat scans as a backstop: the allowlist and human review decide what belongs in a public export.
