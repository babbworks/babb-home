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

The documents do not yet define that boundary as a protocol. They leave open how requests are authenticated, how accounting is recorded, whether an Island can delegate limits, and what happens when a remote authority is unavailable. The relationship between Telux and Outstack also shifts across the source set: some descriptions place Outstack within a Telux-centered stack, while the later Outstack blueprint describes a standalone Alpine-derived operating system.

Until those choices are resolved, it is safer to treat the connection as a research direction rather than an implemented integration. A useful next artifact would specify the request, local policy decision, durable record, and failure response for one concrete resource exchange.

Sources: [Telux research summary](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/TELUX/Telux%20and%20Outstack%20Summary.md) and [Outstack System](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/Outstack%20System.md).
