---
layout: note
title: "Outstack's enforcement boundary depends on the platform"
date: 2026-12-06
excerpt: "The source set spans Alpine, Android, kernel hooks, hardware power domains, and MCU-based field devices; they are not interchangeable implementations."
category: research
section: outstack
tags: [outstack, hardware, field-devices, architecture, power]
permalink: /standards/outstack/notes/outstack-enforcement-boundaries/
---

Outstack source material describes several different execution environments. The standalone Outstack System document sketches an Alpine-derived operating system. The ZAKO Outstack Protocol describes a governance daemon that works with platform power interfaces. The TeluxOS AOSP track considers adapting that model to Android on the Cat S22. The open-hardware TeluxOS track explores Alpine and mainline Linux on a purpose-selected device. Field-device studies also consider cases where a small MCU and RTOS may be preferable to Linux.

These are related directions, but they make different assumptions about what can be enforced. A userspace daemon can observe state and coordinate services. Kernel controls can constrain processes more directly. A hardware power domain can remove power from a peripheral, but only if the SoC and board expose that control. An independently programmable MCU could continue governing a system while the main CPU sleeps; the Cat S22's Qualcomm RPM is independently running but not open to custom firmware, according to the Bedrock assessment.

The field-device architecture adds another boundary: a central Linux gateway may coordinate records and connectivity while an MCU/RTOS owns time-critical sensing and power safety. Outstack does not yet have a single documented deployment profile that resolves where its policy authority lives across these cases.

For each target, the implementation record should identify the policy owner, the signal source, the enforcement mechanism, failure behavior when the daemon stalls, and the tests showing that a denied workload actually stays stopped. That platform matrix would let the same protocol be mapped honestly without claiming equal guarantees from unlike hardware.

Sources: [Outstack System](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/Outstack%20System.md), [field-device architecture](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/embedded_field_device_architecture.md), [embedded approaches](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/embedded_system_approaches.md), and [Bedrock Purity Assessment](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/TELUXOS-PROBES/TeluxOS-Bedrock-Purity-Assessment.md).
