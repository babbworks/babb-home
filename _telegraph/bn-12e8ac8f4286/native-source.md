---
layout: note
title: "The exchange boundary between Telux and Outstack remains open"
date: 2026-12-06
excerpt: "The research connects identity, transactions, and resource control without fixing their interface."
category: research
section: telux
tags: [exchange, transactions, outstack, architecture]
permalink: /standards/telux/notes/exchange-and-power-boundary/
---

The Telux material treats secure exchange and group authority as central concerns. Related Outstack writing explores control over system resources, including power and admission. Together, these ideas suggest a boundary where an authorized group action may request a resource change, while the local system retains the ability to enforce safety and availability constraints.

The June 2026 Telux and Outstack Protocol documents define pieces of this boundary: Telux names identity, capability, and ledger responsibilities; Outstack names power modes, process classes, and power records. The earlier research summary and standalone Alpine-derived Outstack blueprint describe a different framing, so the relationship between them still needs a canonical statement. Open questions include how a request is authenticated, how a resource decision is attributed, whether an Island can delegate limits, and what happens when remote authority is unavailable.

The protocol descriptions are specifications, not proof of a deployed integration. A useful next artifact would connect a request, local policy decision, durable record, and failure response for one concrete resource exchange, then test it against a named platform.

Sources: [Telux Protocol v1.0](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/PROTOCOLS/Telux-Protocol-v1.md), [Outstack Protocol v1.0](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/PROTOCOLS/Outstack-Protocol-v1.md), [Telux research summary](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/TELUX/Telux%20and%20Outstack%20Summary.md), and [Outstack System](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/Outstack%20System.md).
