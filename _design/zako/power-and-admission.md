---
---
Outstack makes available energy part of the system's execution policy. The Outstack Protocol defines power modes, workload classes, admission gates, records for state changes, and service behavior under constrained conditions. A distribution supplies hardware-specific thresholds and actuators; the protocol's mode names alone cannot guarantee a device's runtime or enforce a process boundary.
{: .plain}

### Modes describe a changing service budget

The [Outstack Protocol v1](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/PROTOCOLS/Outstack-Protocol-v1.md) defines five operating modes: Full Power, Standard, Conservation, Critical Reserve, and Emergency. As conditions worsen, the distribution is expected to preserve increasingly smaller sets of work. The protocol considers battery state alongside temperature, CPU draw, and charging state; it also describes a thermal override and a sampling loop in `outstack-powerd`.

Mode changes should use thresholds and hysteresis so a device does not repeatedly switch states when a sensor fluctuates near a boundary. Thresholds, sampling intervals, battery capacity, and charging behavior belong to a performance index or distribution profile. The [Performance Constants Index](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/CORE/ZAKO-Performance-Constants-Index-v1.md) collects candidate values; the Ya / Cat S22 profile provides its own operating table. Neither should be presented as a universal threshold for every device.

### Classes describe workload expectations

The protocol names five process classes: CRITICAL, INTERACTIVE, BACKGROUND, DEFERRED, and OPPORTUNISTIC. A class expresses what service behavior is expected as the mode changes. CRITICAL work must remain available; interactive work may be reduced or delayed under tighter modes; background and deferred work can be held; opportunistic work is suitable only when resources are available. The detailed service contracts in Outstack specify startup, suspension, restoration, and response expectations for each class.

A class declaration is a policy input, not enforcement by itself. The system must decide who is allowed to declare CRITICAL, validate that claim, and apply it to the running process. SIMBA says external services cannot claim the CRITICAL class. A distribution profile may need a signed service manifest, a process supervisor, cgroups or equivalent controls, and platform hooks that prevent a process from bypassing admission rules.

### Admission and restoration form a lifecycle

When Outstack closes a gate, it may delay a launch, freeze or stop a workload, reduce a service's resource access, or apply platform-specific controls. When a mode improves, restoration must preserve state and avoid launching all deferred work at once. The protocol describes a gate record and restoration behavior; the exact mechanisms vary with operating system and available kernel controls.

The design should distinguish policy from actuator. The mode and process matrix states which work ought to run. A daemon can request that work be suspended. A cgroup or framework can apply a soft limit. A kernel hook can reject execution at a defined boundary. Hardware power gating may remove power from a component, but only where the board exposes a controllable domain. These controls have different bypass resistance and different failure modes; they should not all be described simply as “enforced.”

### Power changes are recorded events

Outstack models mode transitions and selected power observations as records in a power ledger. The record trail can explain why the system admitted or delayed a class of work and can support later tuning. The daemon's startup, sampling, thermal override, and shutdown sequences are specified as part of the protocol. Telux ledger durability and signing are intended to carry these records through the same record architecture as other services.

This creates a reliability dependency: the power controller needs enough execution budget to record a transition and notify services during a low-power event. The protocol assigns important work to high-priority classes, but every dependency also consumes energy. A profile should identify the minimum reserve for ledger writes, key operations, radio standby, and telephony, then test that reserve on its target device.

### Profiles connect policy to hardware

The [Outstack package configuration](https://github.com/babbworks/mobileos/blob/8c33c650e8090e810324d35d0ecf1c5f12319082/ZAKO/PACKAGES/zako-outstack.md) describes distribution-supplied mode thresholds, governors, core parking, display timeouts, radio behavior, and ledger settings. CatFlip working notes add process-class assignments, power-mode configuration, and a tuning log. The broader Outstack research compares approaches from embedded and automotive systems, explores deployment scenarios, and maps candidate state transitions to the QM215 platform.

These sources provide a rich design space, not a single tested hardware contract. A Cat S22 profile can specify intended thresholds and targets, but those values need measured current draw, temperature behavior, transition latency, and survival time across real workloads. A different battery, SoC, modem, kernel, or charging circuit requires a separately justified profile.

The current source tree contains C files and test programs for `outstack-powerd`. The engineering inventory also contains an earlier status table that lists the daemon as “specified, no code.” The discrepancy likely reflects different project stages; it must be resolved against dated commits and test evidence before the site states implementation maturity.

### Open questions

#### Which controls are hard guarantees?

The protocol and research material discuss daemon policy, cgroups, kernel hooks, SELinux, and hardware controls. A distribution should map each rule to its actual enforcement point and document what remains bypassable when a component is compromised.

#### What workload must survive Emergency mode?

The profile should name the minimum service set, its power reserve, and how telephony, emergency signaling, identity signing, ledger writes, and pending exchange recovery interact. A mode table without an agreed priority policy cannot determine that trade-off.

#### How are transitions measured and tuned?

The sources propose sampling and hysteresis. Reproducible profile evidence needs the battery and thermal sensors used, charging conditions, workloads, transition timing, false-trigger rate, and power consumed by measurement and record keeping.

#### What is the normative boundary with Telux?

Telux Protocol v1 assigns a class to each daemon in its service descriptions, while Outstack owns the process-class model. The two protocols need one authority for priority assignments and a versioned mechanism for a service to declare and revise its class.
