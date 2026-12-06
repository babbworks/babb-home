---
---
Telux connects exchanges between group members to a record of who provided what, under which authority, and with what outcome. It also proposes treating power as a budget attached to an Island or group, so unexpected consumption can be investigated as a security signal. The June 2026 protocol set supplies more detail: Telux describes a SEND/RECEIVE exchange and daemon responsibilities, while BitLedger and Outstack specify record and power-governance mechanisms. Earlier research is a separate design generation and leaves accounting questions open.
{: .plain}

### An exchange is intended to leave evidence

The research describes recording an exchange before it completes, then hashing, signing, and distributing the record according to visibility rules. A group member should be able to inspect service-to-service interactions much as a person reads a conversation, while access to the record remains scoped by Island sovereignty. The design goal is not simply verbose logging; it is an attributable record of interactions and obligations between entities.

This proposal raises a transactional question: what does “before it completes” require? If a payment-like exchange changes two parties' state, the record may need to be durable before either side treats the operation as complete. If the exchange is a query or message, a record can instead describe the request, response, and authority decision. Those operations have different atomicity and recovery needs. Telux Protocol v1 adds a SEND/RECEIVE cycle and ledger daemon roles. A review should still test whether its commit point and recovery behavior are sufficient for different transaction classes, particularly when only one participant receives a record.

The early research references a shorthand accounting notation and says it was not documented in the files available at that time. The later ZAKO Standard and BitLedger v3 document provide a specific wire representation and conservation model. That advances the record design, but does not resolve every domain unit, rounding rule, transaction finality question, or measurement trust. Hashes and signatures can protect bytes from later alteration; they cannot prove that a sensor measured power correctly.

### Power is part of the authority model

The proposal assigns electricity budgets to Islands. A budget violation is treated as a possible security event, and an execution gate could check whether the Island has enough budget for a new process. Outstack's earlier power-governance notes add operational modes and process classes, while the later Outstack system document proposes a userspace daemon, power domains, and violation actions such as throttling, power-gating, or denial.

These ideas need a clear division of responsibility. Telux can say which Island owns or is accountable for a resource request. Outstack can measure platform state and apply supported controls. The kernel or hardware may perform the actual limit or power cut. A ledger can record the decision and measured result. Without these boundaries, a policy may claim it can revoke power from a peripheral that the platform cannot independently switch off.

Power measurements also need uncertainty. A sensor reading may be delayed, sampled at a different interval, or unavailable. A process can share a power domain with other members. A physical cut may affect services outside the Island that requested it. An implementation therefore needs to distinguish an assigned budget, a measured estimate, a policy decision, and an observed hardware action. They are related, but one is not proof of another.

### Visibility and durability trade off

Group members need enough record detail to audit obligations, while identity and activity records can expose sensitive behavior. A single full-detail log is easy to query but creates broad access and retention risks. Separate visibility tiers can limit disclosure, but require precise rules for redaction, proofs, and cross-tier references. Local append-only records suit devices that operate offline, but remote federation later needs conflict, synchronization, and time-ordering rules.

Telux Protocol v1 includes key rotation and exchange records, while the system standard describes amendments rather than destructive edits. Record retention, correction authorization, and the behavior when a signer is unavailable still need explicit profile and service rules. An audit system that cannot accept a transaction when offline may block essential work. One that accepts without durable evidence weakens the accountability goal. The protocol must say which exchanges may be buffered and how a later sync proves continuity.

### Open questions

#### What is the exchange record grammar?

A compact binary format could suit constrained devices but is harder to inspect and evolve. Canonical text or JSON is easier to debug but more expensive on the wire and in storage. The research mentions several encoding families but chooses none. Whatever the format, it needs required fields, canonicalization, replay behavior, and conformance fixtures.

#### What does a power budget account for?

Electrical energy, instantaneous power, battery state, and runtime estimates answer different questions. A budget based on energy over a time window supports conservation accounting; a peak-power limit protects hardware; a battery threshold governs survival policy. The source uses “budget” across these concerns without defining its unit or accounting window.

#### When does the record become authoritative?

Possible routes include local durable append before an operation, signed receipts after both parties accept, or a two-phase protocol across multiple services. Each has different latency and failure behavior. The research states the intended write-ahead direction but does not give a recovery protocol.
