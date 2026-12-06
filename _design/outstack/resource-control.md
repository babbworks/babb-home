---
---
Outstack is a research concept that joins operating-system security with power governance. Its central question is whether a system can make access to a resource visible and bounded, then remove access through software controls or, where the hardware supports it, by switching off the resource's power. The corpus describes more than one role for Outstack, so this page treats the architecture as unsettled. The June 2026 ZAKO Outstack Protocol defines power governance as a platform-facing system contract, while the standalone Alpine blueprint frames Outstack as an operating-system distribution.
{: .plain}

### Two documents place Outstack at different levels

An earlier January 2025 vision treats Outstack as a power-aware kernel and scheduler inside the Telux system. In that framing, Outstack governs process classes and power modes, records transitions, and provides the bedrock service layer for group sovereignty. A later January 2025 design document instead describes Outstack as a standalone Alpine-derived operating system focused on security and power management. A summary of the research explicitly calls out this split in identity.

The difference changes the system boundary. If Outstack is a Telux service layer, its contract is with Telux groups, Islands, and exchange records. It could be one service or a vertical stack of userspace and kernel pieces. If Outstack is an operating system, its contract is with the hardware platform, its administrators, installed services, and update process; Telux would run on or alongside it. The source set does not fully reconcile these design generations. Protocol v1 gives Outstack a concrete role in the ZAKO stack, but the separate Alpine blueprint still describes a standalone OS. The Start page should explain both and avoid implying that the Alpine image is the only or current implementation target.

The later standalone design gives a more concrete OS outline. It proposes tracking Alpine's kernel source, adding hardened configuration and per-board settings, using a custom init, and combining Alpine packages with rebuilt hardened packages and Outstack-specific tools. It also proposes verified boot, a read-only verified root, process confinement, and default-deny network policy. These are design elements in a document, not a build manifest or release. Separately, the ZAKO OS repository contains Outstack daemon component work and tests. That work is evidence of activity, but does not show that the standalone Alpine blueprint and its protections have been integrated into a release.

### Resource control links policy to mechanisms

The design's four tenets are default deny, hierarchical isolation, verifiable state, and graceful degradation. They describe desired properties, but each needs a measurable contract. “Default deny” might apply to process execution, network access, device power, or all three. “Verifiable state” needs an attestation format and a trusted source for measurements. “Graceful degradation” needs a rule for preserving essential operations while reducing optional work.

An implementation would have at least three responsibilities. Policy decides which actor may use a resource. The kernel or a service applies a software boundary, such as a capability or process confinement rule. The platform may provide a physical control, such as a switchable rail, that removes power from a device. These layers provide different guarantees. Denying a process's access does not prove the peripheral is electrically off; cutting a shared rail may affect other approved processes.

The design also needs a maintenance model. The Outstack document says to track Alpine kernel sources and layer configuration rather than maintain a kernel fork. The Telux summary separately recommends a vendored fork model for long-term control. Those recommendations concern different scopes but they still need reconciliation: who carries security fixes, how board changes are tested, and which versions remain supported.

### Open questions

#### Is Outstack the host OS, a Telux subsystem, or both under distinct profiles?

One route is to select the standalone OS as the primary definition and describe the Telux service integration separately. That clarifies the boot and update boundary but narrows the earlier kernel-governor concept. Another is to define Outstack as a set of services that can run on different operating systems. That may improve portability but weakens the direct control implied by a purpose-built kernel and image. A third is to keep both profiles under one name, with explicit profiles and separate conformance claims. The research has not chosen.

#### What is physically isolatable on each target?

CPU, memory, and network boundaries are usually software or SoC-managed. A discrete modem or sensor on a switched rail may be power-gated directly. The design needs a board capability description so policy cannot promise a physical cut where hardware offers only software suspend.

#### What upstream and support policy can be maintained?

Tracking upstream reduces divergence but leaves behavior subject to upstream change. A long-lived fork increases control but makes security maintenance a continuing obligation. The target devices, release cadence, and support lifetime determine which cost is acceptable.
