---
---
Outstack places power state in the system's execution policy. ZAKO's Outstack Protocol describes five modes, five workload classes, recorded transitions, and a daemon that coordinates admission with platform controls.
{: .plain}

### Power availability is a governed resource

The protocol argues that a mobile device cannot promise availability while treating battery as an uncoordinated application concern. It defines modes from Full Power through Emergency. Each mode permits a different set of process classes, while distribution profiles set thresholds and charging behavior. Thermal state may trigger an override, and hysteresis is intended to prevent rapid transitions near a boundary.

The proposed mode transition records an event before services react to it. `outstack-powerd` samples battery and thermal inputs, confirms significant transitions, emits a system signal, writes a POWER_CHANGE record, updates its state, and enforces gates. Services are expected to declare a class and honor the corresponding contract. Work in progress should reach safe checkpoints, preserve staged records, and resume when constraints relax.

This model links availability, power accounting, and process authority. It also makes Outstack more than a battery interface: the proposal tries to define which work may be initiated, continued, delayed, or interrupted at each resource state.

### Enforcement depends on a particular platform

The protocol sits above existing operating-system power management, while related reports explore kernel hooks, cgroups, SELinux, hardware power domains, and an MCU/RTOS boundary. Those mechanisms provide different strengths. A userspace daemon can coordinate but may fail or be bypassed by privileged code. Kernel gating is more direct but raises compatibility and maintenance costs. A switched hardware domain can physically remove peripheral power only when the board exposes it. An always-on processor may help, but the Cat S22's Qualcomm RPM is not programmable by the project, according to the bedrock assessment.

The standalone Alpine-derived OS blueprint is another design generation, not automatically the implementation of the ZAKO protocol. The field-device research also questions whether Linux should govern every low-power sensor and handheld function. A platform profile must therefore name which mechanism enforces each rule and which guarantees are unavailable.

### Open questions

#### Which mode and class vocabulary is canonical?

Early research examples, the protocol v1 mode table, and the Ya-CatS22 profile differ in names and thresholds. The protocol's profile model may explain some differences, but the source set needs a precedence rule and conformance tests.

#### What happens when the governor fails?

Startup before services, daemon crash, corrupted battery readings, thermal emergencies, and power loss during a ledger write need defined safe behavior. These are part of the contract, not implementation details.
