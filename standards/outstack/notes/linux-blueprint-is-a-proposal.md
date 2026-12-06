---
layout: note
title: "Outstack's Linux blueprint is still a proposal"
date: 2026-12-06
excerpt: "The architecture outlines an Alpine-derived system, but the repository does not document a working implementation."
category: research
section: outstack
tags: [linux, alpine, architecture, implementation]
permalink: /standards/outstack/notes/linux-blueprint-is-a-proposal/
---

The Outstack System document sketches a structured operating system based on Alpine Linux. It proposes keeping close to the upstream kernel while adding system-level ideas around default-deny behavior, isolation, attestation, and graceful degradation.

The document is an architecture proposal. Its follow-up work list still calls out areas such as the power daemon, `outstack-init`, device-tree overlays, continuous integration, and attestation. The broader repository does contain an Outstack protocol v1 draft and power-daemon component work inside the ZAKO OS workspace. That is related implementation activity, but it does not establish that the standalone Alpine-derived system described here has been built or released.

That distinction keeps the scope clear: the standalone blueprint offers a direction and constraints to investigate; the ZAKO protocol and code tree represent a related implementation track. The available sources do not yet show a release that integrates the blueprint's Alpine base with tested policy mechanisms on real hardware.

Sources: [Outstack System](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/Outstack%20System.md), [Outstack Protocol v1.0](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/PROTOCOLS/Outstack-Protocol-v1.md), and [ZAKO OS component workspace](https://github.com/babbworks/mobileos/tree/HEAD/zako-os-v1/system/components).
