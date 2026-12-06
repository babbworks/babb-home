---
---
The Outstack system document sketches a hardened Linux image, a power daemon, package tiers, and signed updates. Its own follow-up list says that core daemon behavior, initialization, board overlays, continuous integration, and attestation still need design work. The source set now includes an Outstack Protocol v1, ZAKO daemon components, and host-test reports. These are specification and implementation evidence, not a shipped standalone Outstack operating system or measured device-level security guarantee.
{: .plain}

### The daemon needs a narrow, testable contract

The proposed `outstack-powerd` reads battery and thermal state, tracks power budgets, applies mode rules, and coordinates suspend and wake sources. The Outstack Protocol v1 names battery, thermal, CPU draw, and charging inputs and specifies a sampling loop. Earlier standalone-OS and field-device documents add powercap/RAPL, INA sensors, SoC PMICs, and Linux power-supply interfaces. The Android/QM215 notes map several concrete sysfs and cgroup paths for one platform. They also raise questions about battery calibration, thermal zones, CPU governors, radio control, and which layer can actually power down a device.

The protocol now specifies a daemon role, inputs, sampling, hysteresis, thermal override, and transition records. The C workspace reports an Outstack component and host tests. Review should verify that implementation distinguishes measured, stale, missing, and impossible values; reports which controls succeeded; and reconciles gates after a daemon restart without restoring forbidden work or leaving processes frozen. The available sources do not yet establish the full crash-recovery contract.

### The OS plan combines several substantial systems

The standalone design proposes verified boot, a read-only root filesystem, runtime integrity checks, AppArmor and Landlock, default-deny networking, encrypted mutable data, an A/B image layout, a recovery partition, signed OTA updates, and package tiers. It also names profile builds for minimal, IoT sensor, and gateway devices. Each item is a proposal in a design document; the corpus does not provide a reproducible image or CI run showing them working together.

These components have dependencies. An A/B update needs a trusted signing key, boot-success signal, rollback policy, and a way to recover if both slots fail. A read-only verified root changes how updates and local state are stored. A network default-deny policy needs a bootstrap route for provisioning and updates. A device profile needs a precise list of included services and a conformance claim. The image plan must be evaluated as one system, not as a list of independent security controls.

### Evidence should be part of the design

The repository includes an Outstack daemon component and host-test reports, alongside the standalone OS blueprint and platform maps. The reviewed source set does not establish a built standalone Outstack image, integrated package repository, completed CI pipeline, or device-level conformance suite. A useful next prototype should be narrowly scoped to one board and one power policy: read validated sensors, enter and exit defined states with hysteresis, gate a declared process group, record each decision, and recover after reboot. This is a validation step for the existing protocol and component work, not a claim that no prototype exists.

Such a probe would answer practical questions before claims become broad: Can the chosen sensors be read reliably? Does the process freezer behave as expected on the target kernel? How much energy does sampling and recording consume? Does the system restore services without violating policy? Can an administrator reconstruct the transition history after a forced power loss? These are proposed evaluation questions, not results already obtained.

### Open questions

#### What is the first reproducible artifact?

A daemon prototype tests policy and interfaces quickly, but cannot validate verified boot or image recovery. A minimal signed image tests the OS pipeline, but may leave mode enforcement unimplemented. A board-level power-control demo tests physical isolation but may not exercise the full policy model. The owner needs to choose the first artifact and the claim it is meant to support.

#### Who maintains the kernel and package stream?

Tracking Alpine reduces fork maintenance but requires a tested cadence for configuration changes and upstream package updates. A vendored fork gives more control but creates a long-lived security response obligation. The sources offer both directions in separate contexts and no support policy.

#### What evidence supports the attestation claim?

Attestation could report measured boot state, runtime integrity, process inventory, power measurements, or all of them. Each needs a protected measurement source, signed report format, verifier policy, and privacy scope. Adding power state to a report is not sufficient unless the sensor and path from sensor to report are trusted.

#### Which failures must the first prototype survive?

Candidate tests include sensor loss, mode oscillation, daemon crash, full storage, interrupted update, stale policy, battery removal, thermal emergency, and a peripheral that cannot be switched off. A first profile can choose a smaller subset, but should publish that boundary rather than imply the general design is complete.
