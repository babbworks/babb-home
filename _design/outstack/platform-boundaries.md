---
---
Outstack's research corpus spans phones, Linux gateways, industrial field devices, and microcontroller-based sensors. Those targets do not share the same power controls or software budget. The architecture must therefore state which platform profile it describes and which controls that hardware can actually enforce.
{: .plain}

### A Linux host and a field device expose different controls

On a phone, CPU, Wi-Fi, modem, and display power domains are managed by the SoC, kernel runtime power management, and platform firmware. An Outstack service could influence those domains by controlling which processes run, but it may not be able to switch each device rail directly. The QM215 mapping notes examine battery and thermal sysfs values, CPU frequency controls, cgroups, and Android's Radio Interface Layer. They are a platform study, not a portable Outstack API.

On a field device, a modem, sensor bus, or peripheral may sit on a separate rail controlled by a regulator or GPIO-driven switch. The embedded architecture note explores direct control of those rails and a local, no-network operating model. That makes physical power gating more direct, but it is board-specific: each deployment needs a map from the abstract resource to its regulator, GPIO, PMIC, and safe state. A software policy cannot safely cut a shared rail unless it knows every dependent service.

The distinction matters to security claims. Freezing a process can prevent it from issuing new requests; it does not prove that the peripheral is electrically isolated. A platform driver may suspend a device; that does not necessarily remove all power. A switched rail can remove power, but may also remove a resource required by other approved functions. The interface should report the action actually achieved, not only the action requested.

### The corpus does not choose one compute architecture

The Outstack OS document describes an Alpine-derived Linux distribution for x86_64, aarch64, armv7, and eventually RISC-V. Its image, package, and hardening plans fit a Linux host or gateway. Separate embedded research compares Linux, microkernels, RTOS, asynchronous bare-metal loops, and TrustZone. It argues that a small MCU such as ESP32 cannot run a conventional Linux kernel and proposes tool-based firmware with declared power budgets and run intervals instead.

For battery-powered handheld tools, the embedded comparison explicitly advises against Linux/Outstack for now because of overhead. It suggests an RTOS or bare-metal design for the tool, with a Linux gateway or development system as a possible companion. The field-device architecture similarly treats Linux Outstack and MCU firmware as different deployment roles, not as one image that runs everywhere.

This is a meaningful scope tension. The standalone OS design names portable and embedded targets, while the hardware analysis says some of those devices should use firmware rather than Linux. A family of profiles could resolve the tension: Linux on gateways, a smaller kernel or RTOS on field nodes, with shared vocabulary for budgets and records. But that would require a specified protocol and evidence that the resource semantics remain equivalent across runtimes. The sources do not yet define such a profile family.

### Offline operation changes the trust and timing model

The field-device research assumes intermittent or absent networks, unreliable power, physical exposure, and no operator present much of the time. It proposes local record writes and later synchronization, local power decisions, and device-specific time handling. These assumptions make remote policy refresh impossible at the moment it is needed. Cached grants and local safety rules must have bounded lifetimes and explicit authority.

The source also distinguishes wall-clock time from logical ordering because a device's real-time clock can drift without network synchronization. That issue affects audit and federation: a record may need both a human-facing timestamp with uncertainty and an ordering mechanism that survives later clock correction. The current Outstack materials do not define a canonical offline record protocol.

### Open questions

#### Which platforms are first-class targets?

One route is to begin with Linux gateways where the OS security stack, cgroups, and package model are available. Another is to begin with MCU field devices where power domains are directly controlled but the operating system is much smaller. Supporting both from the start broadens the architecture but multiplies test and maintenance work. The research provides no selected launch target.

#### What is the hardware capability contract?

Each board could publish a capability map naming measurable sensors, software controls, switchable rails, shared dependencies, and failure behavior. A common interface improves policy portability but may hide important differences. A per-board interface preserves detail but complicates the daemon and conformance suite.

#### How do devices synchronize offline records?

Local append-only storage preserves evidence during an outage, but later federation needs duplicate detection, ordering, clock correction, and key revocation. These rules affect both Outstack and Telux and need a shared specification before field nodes can claim interoperable audit.
