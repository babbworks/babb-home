---
layout: note
title: "TeluxOS has two prototype tracks and a hardware assessment"
date: 2026-12-06
excerpt: "The repository contains substantial feasibility reports for an AOSP Cat S22 build and a more open hardware design, plus a separate bedrock assessment."
category: research
section: telux
tags: [telux, lab-note, hardware, prototyping, operating-systems]
permalink: /standards/telux/notes/teluxos-prototype-tracks/
---

The local ZAKO corpus includes three substantial TeluxOS reports that were missing from the earlier site overview. They are not all evidence of a working phone, but they document distinct engineering investigations and should be part of the standard's reading map.

The AOSP track studies adapting the Bullitt Cat S22 Flip (QM215) to a de-Googled Android base with Telux services, Islands, identity, exchange records, and Outstack power policy. Its author labels the document a speculation and research track and lays out phased work, including AOSP integration and a later field demonstration. It is best read as an integration plan grounded in a specific device baseline, not as a claim that the proposed OS has shipped.

The open-hardware track investigates a different route: a purpose-built flip device using more open components, with postmarketOS/Alpine, mainline Linux support, a separate modem, and candidate SoCs such as RK3566 or i.MX8M Mini. It compares tradeoffs and sketches a bill of materials and build path. The report itself describes this as a research proposal.

The Bedrock Purity Assessment evaluates what the Cat S22 can and cannot guarantee. It distinguishes hardware-backed key storage and verified system partitions from an application-level append-only ledger, notes the limitations of the locked Qualcomm power co-processor, and examines the bootloader trust boundary. Its percentages are the author's assessment, not independently measured conformance scores.

Together these files describe a practical AOSP path and a more ambitious open-hardware path. They should stay distinct: the first reuses available hardware and vendor components; the second trades near-term feasibility for greater control over the hardware stack. Neither report replaces the ZAKO distribution profile or supplies a reproducible build and test result for a released device.

Sources: [AOSP prototype track](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/TELUXOS-PROBES/TeluxOS-AOSP-Prototype.md), [open-hardware track](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/TELUXOS-PROBES/TeluxOS-OpenHardware-Prototype.md), and [Bedrock Purity Assessment](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/TELUXOS-PROBES/TeluxOS-Bedrock-Purity-Assessment.md).
