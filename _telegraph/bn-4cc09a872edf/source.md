# Public exports, tiers and allowlists

The machine-flows folder holds more than should be shared widely: machine details, personal notes, plans with private names. Yet much of it is generic and worth sharing. The answer in the architecture is tiers, each a filtered projection of the one above, produced rather than curated. This note combines the architecture's section on tiers with the design note on public allowlists.

## Three tiers

| Tier | Audience | Holds |
| --- | --- | --- |
| Personal | The owner | Everything, including machine details and personal notes |
| Organization | A company or team | The shared flows that concern the organization, without the owner's machine-level details |
| Public | Anyone | Generic, reusable parts and placeholder examples only |

## How a tier is produced

1. A manifest per tier lists the paths that tier may contain. A path is in a tier only if its manifest says so.
2. An export command previews what would be published, runs a scan, and writes only on apply. The scan looks for secrets, and for the public tier also machine-local paths, account and organization names, and ticket keys.
3. The public repository starts with fresh history, because earlier private histories contain data that must not be published.
4. Every tier has a README with the same outline: what it is, the layout, the ideas that hold it together, where to start.

## Select files explicitly

A reliable public export starts from an empty destination and selects only reviewed files. New local files stay private until someone deliberately adds them to the publication map. Keep the allowlist beside the source project, but outside the public export if it contains real organization names or private paths.

## Publish generic rewrites

When a useful source document contains local details, write a separate generic version. Map that version into the public tree and keep the original in its local tier. The relationship stays visible without exporting the source content.

## Preview and review

Run the exporter in preview mode. Review every selected path and each finding, then apply only when the result is clean. Treat scans as a backstop: the allowlist and human review decide what belongs in a public export.

## Where it stands

The architecture marks tiers as designed. Today the working mechanism is a whitelist ignore file: everything is ignored first, and generic paths are un-ignored one by one, so a new file is never published by accident. It gives two views, everything local or the whitelist, and cannot express a third; per-tier manifests replace it. Tiers by projection mean the shareable layer can be rebuilt and checked at any time instead of curated by memory.
