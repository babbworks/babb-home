---
---
ZAKO's record model treats an event as a signed, attributable change and uses BitPads and BitLedger to carry it. Quantified transfers are supposed to conserve across the record batch, making a valid exchange structurally checkable.
{: .plain}

### Records preserve a history of change

The ZAKO Standard states that records are not deleted; corrections arrive as later records that amend or supersede earlier ones. BitPads provides the framing layer, with a meta byte identifying the frame type before the receiver handles the payload. The standard describes four frame types with different costs, from a one-byte signal to a fuller record. This permits small control signals and richer records to share a protocol family.

BitLedger v3 is specified as a 40-bit double-entry accounting record. The standard extends the idea to conserved scalar domains such as energy, data, time, and service obligations, with domain meaning declared separately from the underlying wire representation. Integrity checks are layered: a session checksum, mirrored direction and status bits, and the balance invariant.

The architectural benefit is that applications can share a small record substrate while retaining domain-specific meaning. But the record alone is not a complete transaction. The surrounding protocol must identify participants, authorize each side, determine when a batch is final, prevent replay, and define what happens if only one party records an exchange.

### Conservation is a constraint, not an outcome guarantee

An encoding rule can reject an imbalanced batch. That does not prove that the real-world exchange occurred, that each party interpreted the domain correctly, or that both parties durably committed the same exchange. Those guarantees require transaction sequencing and reconciliation behavior in Telux and the ledger service.

The Telux Protocol describes bilateral SEND/RECEIVE steps and ledger responsibilities; those rules should be reviewed alongside BitLedger's byte-level invariants. Test vectors should include invalid balances, corrupted checksums, replayed records, partial delivery, key rotation, and divergent local ledgers. The source corpus includes libraries and tests, but each result needs a reproducible command and source revision to serve as conformance evidence.

### Open questions

#### How are corrections represented without erasing provenance?

The standard says later records amend or supersede earlier ones. The record relationship, reason code, authorization, and fold semantics must be precise enough for independent readers to derive the current state without losing the original event.

#### Which quantities are actually in scope?

Money, energy, time, data, and service obligations have different measurement and rounding rules. Each domain needs units, precision, sign conventions, and a rule for uncertainty before conservation can be checked consistently.
