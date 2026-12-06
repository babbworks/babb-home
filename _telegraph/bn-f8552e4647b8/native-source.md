---
layout: note
title: "Outstack Protocol v1 specifies modes, classes, and gates"
date: 2026-12-06
excerpt: "The protocol draft describes how battery and thermal signals lead to process admission, recorded transitions, and restoration."
category: research
section: outstack
tags: [outstack, system-architecture, power-management, modes, process]
permalink: /standards/outstack/notes/outstack-protocol-v1/
---

The Outstack Protocol v1.0 draft, dated June 1, 2026, is a detailed power-governance specification. It places Outstack above the platform's existing power management: hardware and kernel interfaces provide signals and controls, while `outstack-powerd` translates system state into rules for which workload classes may run.

The draft defines five modes—Full Power, Standard, Conservation, Critical Reserve, and Emergency—and five process classes. Battery thresholds are configurable by a distribution profile; thermal conditions can override ordinary threshold behavior. Hysteresis is intended to prevent rapid mode oscillation. Each daemon declares a process class, and its contract describes what it must do when work is deferred or suspended.

Transitions have an ordered path: detect and confirm a condition, emit a mode signal, write the power-change record, update state, then enforce gates and notify services. The protocol describes gate and restoration records, a power ledger, daemon startup and shutdown behavior, sampling cadence, charging overrides, and constrained hardware profiles. This is enough detail to review as a protocol proposal rather than a generic claim that the system is "power aware."

### Reconcile earlier research before treating thresholds as normative

The early Outstack research and state-machine examples use shorthand modes and threshold values that differ from the June v1 protocol and the Ya/Cat S22 distribution profile. The v1 protocol itself says thresholds belong to distribution profiles, which suggests that some variation is intentional. The current corpus still needs a clear precedence rule: which names are canonical, which values are defaults, and how conformance is tested across profiles. The narrative scenarios should not be presented as passing executable tests unless there is a test harness and result tied to them.

The repository contains an Outstack daemon component in the ZAKO OS workspace. That establishes implementation activity, not proof that a kernel or Android integration enforces the protocol on target hardware. The next evidence step is to connect a mode transition to reproducible host tests and then to measured device behavior.

Sources: [Outstack Protocol v1.0](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/PROTOCOLS/Outstack-Protocol-v1.md), [early state-machine examples](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/RESEARCH/OUTSTACK/state_machine_examples.md), and [Ya/Cat S22 profile](https://github.com/babbworks/mobileos/blob/HEAD/ZAKO/DISTRIBUTIONS/PROFILES/Ya-CatS22.md).
