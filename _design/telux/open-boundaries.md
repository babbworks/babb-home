---
---
The Telux research names unresolved questions at the places where authority must outlast a process, a device, or a network connection. These are not small details to defer until implementation: identity, succession, cross-Island communication, time, and bootstrap determine whether two independent systems can agree on who was allowed to do what.
{: .plain}

### Identity must work for machines and people

Non-human members include services, APIs, AI models, and physical devices. A stable identity lets a Sovereign grant authority to the intended entity; a credential proves control of that identity at a particular moment. A certificate, token, hardware key, or decentralized identifier can each fill part of that role, but they make different assumptions about issuer trust, key recovery, delegation, and offline operation.

The research names W3C DIDs as an identity direction in the overview article, but a May 2026 analysis still lists the non-human identity model as unresolved. That difference should remain visible: a named candidate is not a complete system choice. The remaining question is which proof is accepted by which Island, and how a member rotates or recovers a key without silently acquiring new authority.

### Authority needs succession and revocation rules

The Sovereign controls group lifecycle and may delegate powers. If that authority is lost, expires, is compromised, or becomes unreachable, the system needs a safe continuation rule. Immediate freeze protects against an unauthorized successor but can strand valid work. Automatic succession preserves availability but requires a trusted and tamper-resistant succession policy. A quorum can avoid a single administrator but adds coordination and availability requirements.

Revocation has a similar timing problem. A local device may be disconnected for hours or days. It can use the last verified grant until a lease expires, require local approval for a narrow set of operations, or fail closed when it cannot refresh authority. Each choice sets a bound on stale authority and a bound on offline availability. The source identifies succession and failure when a Sovereign dies or disconnects, but does not choose among these routes.

### Federation needs shared time and record semantics

Cross-Island communication could occur between groups on one machine, across physical servers, or over long-delay links. A shared broker simplifies policy and ordering but becomes a dependency and a potential authority bottleneck. Direct exchanges reduce reliance on one service but require both Islands to validate identity, capability, record format, and replay protection.

The research also asks how to order exchanges across interstellar latency. Wall-clock timestamps are easy to display but can drift or be corrected. Logical clocks can preserve causal order without agreeing on civil time, but do not say when an event happened in a human calendar. A useful design may need both: event time with uncertainty and causal position for ordering. This is an option to investigate, not a selected Telux time model.

### Bootstrap is the first authority decision

Every later capability chain depends on an initial root. The research asks who is Sovereign over the first Island. A factory key is simple to provision but places trust in manufacturing. An owner ceremony can establish control at first use but needs a recovery story. A multi-party ceremony can distribute trust but makes replacement and unattended deployments harder. The root must also be replaceable when a key is compromised without allowing an attacker to rewrite the history that proves the compromise.

### Open questions

#### How are records represented and corrected?

The accounting notation is referenced but not available in the inspected source set. The format must represent exchange parties, authority, data or resource flow, power, and outcomes. Corrections should be new records that reference the earlier record, rather than edits that erase history; the exact rule is not written down.

#### Who may inspect the Bedrock layer?

The three-layer model places protected keys, kernel enforcement, and immutable audit in Bedrock. The sources ask who can reach it but do not say whether access belongs only to a platform service, a Sovereign, a recovery authority, or an auditor. Broad access can weaken isolation; no recovery access can make a device permanently unrecoverable.

#### What remains available when authority is missing?

The system needs separate answers for starting new groups, continuing existing work, recording exchanges, and applying power policy. Treating all of them as “deny” is secure but may make a disconnected device unusable. Treating all as “allow” permits stale authority. The policy should identify which operations are safe under cached grants and how those actions are reconciled later.
