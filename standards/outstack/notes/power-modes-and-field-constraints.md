---
layout: note
title: "Power modes meet field-device constraints"
date: 2026-12-06
excerpt: "Outstack mode concepts need to be reconciled with the hardware and firmware boundaries described for field devices."
category: research
section: outstack
tags: [power, field-devices, modes, hardware]
permalink: /standards/outstack/notes/power-modes-and-field-constraints/
---

Outstack research explores operating modes that respond to available power and system conditions. Separate field-device analysis describes offline operation, local records, switched power rails, and the constraints of battery-powered equipment. It also cautions that Linux may not be the right control layer for every handheld device; a microcontroller and real-time operating system can be a better fit for low-power functions.

This leaves an important platform question: should Outstack own the power policy, coordinate with firmware, or run only on a gateway that supervises simpler devices? The source set does not settle that choice. It does show that a mode transition needs to account for the hardware boundary and preserve safe local behavior when a network or higher-level service is absent.

The published mode examples are narrative scenarios, not executable tests. Their names and thresholds also differ from another Outstack article, so they should be treated as examples requiring reconciliation rather than normative limits.

Sources: [Embedded field-device architecture](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/embedded_field_device_architecture.md), [Embedded system approaches](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/embedded_system_approaches.md), and [state machine examples](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/state_machine_examples.md).
