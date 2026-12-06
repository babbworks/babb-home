---
layout: note
title: "05 · Append-only, always"
note_title: "Append-only, always"
date: 2026-12-06
catalog_id: pi
section: pi
---

**Nothing written is ever changed. Nothing is ever removed.**

Corrections are new events that supersede their predecessors by reference. The old record stays; the new one overrides it where it points. Chain hashes link segments. Signatures attest to origin.

This is the discipline that makes two devices mergeable after a month apart. There is no "which copy is authoritative" — both are. The merge is the sum of the events, and conflicts become marked amendments, not overwrites.

A log before a storm and a log after a storm sit beside each other in the final record. The history is the product.

**Implication:** reconcile is cheap when nothing was ever erased.

---

<small>Series: [Notes]({{ '/products/pi/notes/' | relative_url }}) &middot; [PI overview]({{ '/products/pi/' | relative_url }}) &middot; [White paper]({{ '/pdfs/babb-for-the-world-and-the-universe-v1.pdf' | relative_url }})</small>
