---
layout: note
title: "Telux's group model separates membership from authority"
date: 2026-12-06
excerpt: "Telux research distinguishes joining a group from gaining authority to act for it."
category: research
section: telux
tags: [group-identity, islands, sovereignty, authority]
permalink: /standards/telux/notes/group-model-and-authority/
---

Telux research describes a group as an identity-bearing object that can include people, devices, and other groups. The proposed `newgroup` operation is meant to create a durable group boundary; an Island is a group operating with its own sovereignty and local authority. Membership therefore does not automatically grant the right to represent the group or commit its resources.

That distinction matters when groups interact. A member may participate in a group while a narrower set of keys, policies, or delegated roles authorizes actions on its behalf. The source material points toward this separation, but does not yet settle how membership changes, delegated authority, or recovery are represented.

The early summary left several cases unresolved. The later Telux Protocol v1 adds a model for DIDs, capability grants, Islands, newgroup lifecycle, and exchange; those clauses should be treated as a more developed design generation. Key recovery, cross-Island trust, and the handling of offline revocation still deserve review against the protocol's exact rules.

Sources: [Telux research summary](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/TELUX/Telux%20and%20Outstack%20Summary.md), [Potential for Telux](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/TELUX/Potential%20for%20Telux.md), and [Telux Protocol v1.0](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/PROTOCOLS/Telux-Protocol-v1.md).
