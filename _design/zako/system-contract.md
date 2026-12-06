---
---
ZAKO is a system-level standard whose source document connects record formats, services, sovereignty, power governance, codebooks, and distribution behavior. A distribution applies that contract to specific hardware and records what is implemented, deferred, or unavailable.
{: .plain}

### The standard is a coordination layer

The ZAKO Standard v1.0 document defines a broad system rather than a single executable. It positions BitPads and BitLedger as the record and exchange substrate, Telux as the identity and sovereignty architecture, and Outstack as the power-governance model. Services such as PADS, Health, Academy, and Agreements use these shared primitives rather than inventing their own record, authority, and execution rules.

This design aims to make each event legible across service boundaries. A task completion, capability grant, power-mode change, or health measurement can be represented as a record in a relevant Island context. A cross-service action should retain its identity, authorization, provenance, and quantity semantics as it passes through the system. The source standard calls this a conservation principle: state changes have corresponding sides and should be provable.

The claim is architectural. Whether one event can be traced end-to-end depends on each implementation honoring the wire format, signing rules, ledger behavior, service contract, and platform protections. A collection of components does not automatically provide those properties; their interfaces and failure behavior need conformance evidence.

### Standard and distribution are separate objects

The Standard says its requirements persist across hardware changes. A distribution profile names the target board, operating-system base, available hardware features, carrier settings, thresholds, and deferred functions. This is a useful separation: a capability unavailable on one board should be recorded as a profile limitation, not silently removed from the system model or represented as though it were implemented.

The Ya / Babb Cat profile is one expression, aimed at the Cat S22 Flip and a Zambia deployment context. It is not the Standard itself, and values such as battery thresholds or target standby time should not be generalized to every ZAKO device.

### Evidence and open questions

The source set contains separately named v1 standard and protocol documents, prototype reports, component source, and a distribution plan. This supports describing ZAKO as a developed specification and active implementation effort. The available documents do not, by themselves, establish that a named device image meets all requirements. That needs an identified source revision, build artifact, test results, platform logs, and an explicit conformance statement.

### Open questions

#### What is the normative hierarchy among v1 documents?

The corpus includes a system standard, protocol documents, codebooks, wire conventions, distribution profiles, and earlier research. A release should identify which requirements are binding and how contradictions between versions are resolved.

#### What counts as a conforming distribution?

The source says a distribution is an expression of the standard, but a measurable pass/fail suite and profile declaration are needed to make that claim testable across hardware.
