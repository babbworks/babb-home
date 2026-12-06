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

The document is an architecture proposal. Its follow-up work list still calls out areas such as the power daemon, `outstack-init`, device-tree overlays, continuous integration, and attestation. The project repository does not currently document a built image or a tested implementation of those pieces, so the design should not be read as a released platform.

That distinction also helps keep the scope honest: the proposal offers a direction and a set of constraints to investigate. It does not yet establish which components exist, which are inherited from Alpine, or how the proposed policy mechanisms behave on real hardware.

Source: [Outstack System](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/Outstack%20System.md).
