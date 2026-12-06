---
layout: note
title: "ZAKO Standard v1.0 is the system-level referent"
date: 2026-12-06
excerpt: "The June 2026 standard gathers records, service contracts, sovereignty, power governance, and distribution profiles under one system model."
category: research
section: zako
tags: [system-architecture]
permalink: /standards/zako/notes/standard-v1-and-its-claims/
---

The ZAKO Standard v1.0 document, dated June 1, 2026, describes itself as the referent for ZAKO distributions. It says the standard defines a canonical record format, service architecture, two-engine model, sovereignty and access rules, power governance, codebooks, and behavioral contracts. A distribution such as Babb Cat is an expression of that standard on particular hardware, with its own profile for available capabilities and deferred features.

The central architecture ties together BitPads and BitLedger for records, Telux for identity and exchange, and Outstack for power governance. The standard states strong principles: interactions produce records, quantified transfers conserve, records are locally created and controlled, and operation should continue without network access. These statements have normative force within the document; they should not be confused with independently verified properties of a particular build.

The repository gives the standard more context than a single file: separate Telux and Outstack protocol v1 documents, distribution and service specs, an infrastructure extension profile, research reports, and an implementation workspace with C libraries and daemon components. A June report in that workspace describes 12 components and 1,207 passing tests on a host system. That is useful evidence of reported software progress, but it is not a reproducible result on this site and does not by itself establish a bootable or conformant Cat S22 distribution.

The clean way to evaluate ZAKO is to follow the links by layer: standard requirements, protocol details, implementation source and test logs, then a named distribution profile and device-level results. The existing version labels are source-document facts; a release status should also name the exact tested build and conformance evidence.

Sources: [ZAKO Standard v1.0](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/CORE/ZAKO-Standard-v1.md), [ZAKO OS v1 engineering workspace](https://github.com/babbworks/mobileos/tree/HEAD/zako-os-v1/system), and [Cat S22 distribution profile](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/DISTRIBUTIONS/PROFILES/Ya-CatS22.md).
