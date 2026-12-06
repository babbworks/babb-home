---
layout: note
title: "Telux Protocol v1 makes exchange the organizing principle"
date: 2026-12-06
excerpt: "The June 2026 protocol draft connects identity, Islands, capabilities, carriers, and ledger operations around bilateral exchange."
category: research
section: telux
tags: [telux, exchange, transactions, system-architecture, group-identity]
permalink: /standards/telux/notes/telux-protocol-v1/
---

The Telux Protocol v1.0 document is substantially more specific than the early Telux research summary. Dated June 1, 2026, it describes exchange as the system's primary goal and treats identity and the ledger as things needed to make exchange trustworthy. A device is modeled as a small sovereign network: local daemons, Islands, and sub-entities exchange records under the same protocol family used for device-to-device exchange.

### The protocol's named parts

The draft defines a W3C `did:key` identity direction, hardware-backed key handling where available, Islands as local security and ledger boundaries, and capability grants for scoped access. Its exchange layer describes a SEND/RECEIVE cycle and bilateral conservation checks. Newgroups are modeled with a shared truth anchor and lifecycle; cross-network exchange extends the same record vocabulary across devices. Carriers such as SMS, QR, Bluetooth, and IP are treated as transport roads rather than the network's identity or authority layer.

It also assigns responsibilities to a daemon triad: `telux-ledgerd` for durable exchange records, `telux-identd` for identity and capability work, and `telux-sharedb` for carrier transport. This gives the design concrete interfaces to review, even though the source does not establish that every daemon or interaction is currently implemented.

### Draft status and evidence

The filename calls this Protocol v1.0, but a version label in a source document is not the same as a ratified standard or demonstrated conformance. The repository also contains a ZAKO implementation workspace with related C components and tests. Those files are evidence of implementation work; a release artifact, traceable protocol test report, and device-level exchange demonstration would be stronger evidence that the stated contracts are met.

The protocol's own conformance section should be read alongside the implementation tree and the CAT S22 profile. Some earlier research questions—especially the shape of authority across Islands and key recovery—may have proposals in v1 that were absent from the initial summary. Those are changes in the record and should be reviewed as design evolution, rather than blended into a single timeless description.

Source: [Telux Protocol v1.0](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/PROTOCOLS/Telux-Protocol-v1.md), [ZAKO Standard v1.0](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/CORE/ZAKO-Standard-v1.md), and [implementation components](https://github.com/babbworks/mobileos/tree/HEAD/zako-os-v1/system/components).
