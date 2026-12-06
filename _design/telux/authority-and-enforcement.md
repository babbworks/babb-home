---
---
The Telux research describes three possible places to enforce authority: userspace services, a Linux Security Module paired with userspace, or deeper kernel changes. The choice determines which actors can bypass a decision, how much platform-specific code is required, and how difficult the system will be to maintain. The early research recommends the middle route as a starting point, but does not record that recommendation as an adopted architecture. Telux Protocol v1 adds concrete userspace roles and exchange responsibilities without settling every kernel enforcement decision.
{: .plain}

### Three enforcement tiers are described

The first tier keeps the model in userspace. The notes name NSS and PAM for identity and login integration, D-Bus or custom IPC for service communication, and cgroups v2 for resource limits. This path is comparatively portable and lets the policy model evolve without changing the kernel. Its stated limit is authority: a sufficiently privileged root process can bypass userspace checks or alter the machinery enforcing them. A userspace-only design would need to define whether root is inside the trust boundary or treated as an administrator who must still be constrained.

The second tier combines userspace services with a custom Linux Security Module. The LSM would enforce selected rules at kernel security hooks, while userspace handles group lifecycle, identity lookup, policy distribution, and higher-level exchange services. The research calls this kernel-enforced and harder to bypass, and recommends it as a starting point. That is a recommendation in a research summary, not evidence that a Telux LSM exists or that its hooks and policy language have been designed. The ZAKO implementation reports show daemon and library work; they should not be read as proof of a kernel policy module.

The third tier adds deeper kernel integration: new system calls, scheduler support, or network-stack changes. It could make group and power state available to more core operations. It also expands the trusted code and creates long-term obligations to carry changes across kernel versions. That cost is significant for a system whose target hardware and maintenance model are still unsettled.

### Enforcement depends on a threat model

“Kernel-enforced” is not a complete security argument. The design must say which kernel components it trusts, whether a device owner can boot another kernel, how secure boot keys are controlled, and what a compromised daemon can still change. The research gestures at a hardware root of trust, protected keys, immutable audit, and a custom LSM, but does not give a complete attack tree or define the system's administrative roles.

The authority model also needs a decision procedure. For any attempted operation, an implementation must identify the actor, the relevant Island and group, the capability being exercised, the current policy, and the outcome to record. A denial should be distinguishable from a failed identity proof, a revoked grant, a resource limit, or a hardware restriction. Otherwise operators cannot tell whether an incident reflects policy, implementation error, or unavailable hardware.

The three-layer Visible, Submerged, and Bedrock picture gives a useful placement vocabulary, but it is not itself an enforcement architecture. The Visible layer names interfaces and member-readable records; the Submerged layer names services and policy enforcement; Bedrock names kernel, key-storage, audit, and power-control mechanisms. Interfaces between the layers still need ownership, failure behavior, and data formats.

### The Outstack relationship remains unsettled

In the Telux framing, Outstack is a service layer that may include a privileged daemon, power governor, sovereignty enforcement, and deeper kernel integration. A separate Outstack design document describes Outstack as a standalone Alpine-derived operating system. Both uses appear in the research corpus. Telux's enforcement design must say whether it consumes Outstack as an operating environment, delegates selected controls to it, or treats “Outstack” as two related system boundaries.

The deployment choice also interacts with authority. If a Telux Island relies on cgroups for power budgets, it inherits the kernel's resource-control semantics and the limits of each platform. If the system uses hardware power domains, it needs a trusted mapping from an Island capability to the physical device being gated. If a Linux root administrator can rewrite that mapping, the physical boundary may outlast ordinary software access controls but not necessarily the entire platform trust chain.

### Open questions

#### Which enforcement tier is the first implementation target?

Userspace is easier to probe and port, but weaker against privileged compromise. An LSM provides a deeper reference boundary, but needs a kernel-support and update plan. Deep kernel integration can expose richer primitives, at a higher maintenance and review cost. The source recommends userspace plus LSM, but the owner has not adopted a target tier.

#### Which actors are inside the root of trust?

The answer affects administrators, Sovereigns, update signers, Outstack daemons, kernel modules, and hardware firmware. A narrow root of trust may reduce the consequences of compromise but require more robust delegation and recovery. A broad root of trust simplifies operations but weakens the claim that authority is independently enforced.

#### What must remain true when an enforcement service fails?

Fail-closed behavior protects confidentiality and resource limits but may make groups unavailable. Fail-open behavior preserves service but can bypass authority. A third option is to retain previously verified policy and reject only operations needing unavailable authority. The design has not specified which operations may continue offline or for how long.
