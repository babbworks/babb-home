---
---
The folder holds more than should be shared widely, so its content is split into three tiers, each a filtered projection of the tier above, never a hand copy. Because a tier is produced rather than curated, the shareable layer can be rebuilt and checked at any time. This repository is the public tier.
{: .plain}

### Three tiers

| Tier | Audience | Holds |
| --- | --- | --- |
| Personal | The owner | Everything, including machine details and personal notes |
| Organization | A company or team | Shared flows that concern the organization, without the owner's machine-level details |
| Public | Anyone | Generic, reusable parts and placeholder examples only |

### How a tier is produced

1. A manifest per tier lists the paths that tier may contain.
2. An export command previews what would be published, runs a scan, and writes only on apply. The scan looks for secrets, and for the public tier also machine-local paths, account and organization names, and ticket keys.
3. The public repository starts with fresh history, because earlier private histories contain data that must not be published.

Treat scans as a backstop: the allowlist and human review decide what belongs in a public export. When a useful document contains local details, a separate generic rewrite is published and the original stays in its tier.

### Status

`ARCHITECTURE.md` marks tiers as designed, not built. Today the only mechanism is the whitelist ignore file, which gives two views (everything local, or the whitelist) and cannot express a third; the manifests replace it.
