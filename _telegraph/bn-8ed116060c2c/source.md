# Claims, evidence and questions to carry forward

This is an understanding-stage ledger. It records the paper's claims and proof obligations without deciding whether they are sound.

## Claims made by the paper

| Claim | What it would mean if established | Evidence present in the paper/repo snapshot |
| --- | --- | --- |
| Four relations are enough for organizational recordkeeping | Structure, properties, authority and quantities can all be represented without a second semantic system | Conceptual derivation and examples; no complete formal semantics here |
| Kernel needs no vocabulary | A stable reader can interpret codes without names; labels can change independently | Architecture described; no seed artifact yet identified in this repo |
| Segment 0 can unfold and validate its own kernel | Rules can be bootstrapped from a small seed without hidden assumptions | Pseudocode and proposed self-check; no implementation in current descriptor |
| Six stored bits suffice | The three context bits are derivable from kind/roles for every valid record | Explicitly not yet tested in the paper |
| Every stored glyph pair has a useful reading | 64 relation/modality/phase combinations provide a complete compact type space | Table of readings, some cells unnamed; mapping is not yet frozen |
| Positional field grammar is unambiguous | No separators/schema labels are needed; readers recover exact values | Pseudocode and examples; no formal grammar/conformance suite shown |
| Header rows can expand mechanically to canonical lines | Compact storage and full lines have identical record identity | Illustrative header; no published vectors/spec in repo snapshot |
| Single `to` fact balances by construction | One direction and quantity encode both bookkeeping sides, avoiding half-transaction states | Conceptual rule and examples; reconciliation with existing Books semantics remains to be demonstrated |
| Sixteen archetypes derive from existing facts | Universal accounting relation can map to domain-specific account pairs | Table and asserted derivation; exporter/test not present here |
| Domain can be declared on things, not lines | Same flow form can print/export as finance, engineering or health | Examples and mapping table; no domain packs/exporter in current repo |
| Compact records retain all useful information | 8–25 characters preserve meaning, auditability and exact round trips | Size estimates and reported corpus result; corpus/harness absent from reviewed checkout |

## Evidence status I can establish from the workspace

- The downloaded `.md` and `.md (1)` have identical SHA-256 (`504835ec…f2c2315b`).
- The PDF is 34 pages, letter-sized, dated Nov 25 2026 in metadata, titled consistently; text extraction follows the Markdown content and helps expose layout hierarchy.
- The repo's current descriptor and README establish a different implemented model: descriptor hash, JSON lines, 64 verbs, 6-bit verb + 2-bit phase.
- The working tree was clean; the branch is two commits behind its configured upstream, so this is a snapshot, not guaranteed latest remote content.
- No tests or executable code were run during this design reading.
- The current repository contains the earlier creation analyses, overview docs and handover, but the paper says its new sections A.4 (steps 27–40) are not yet recorded in a repository/lineage register.
- The stated 75-entry corpus and its test artifacts are not present in the file set inspected in this repository.

## Internal ambiguities or provenance points in the paper

These are questions for the next stage, not conclusions that the design is wrong.

1. **75/75 versus 74/75:** Section 5.2 says 75/75 entries recovered verb names with the full 7-bit position. Appendix A.2 says the kernel-model test had 74/75 round trips. These may be different metrics or revisions, but the paper does not explain that. Which corpus, exact model version and metric does each number refer to?
2. **What is the exact canonical object?** The paper uses “line,” “entry,” “fact,” “bundle,” “full line,” and “canonical full line.” Is the hashed unit a line per entry containing several facts, each full fact line, or a normalized sequence? The exact bytes, newline, time placement and expansion need one normative definition.
3. **Time and address granularity:** identities are “entry and fact” addresses, while positions and seals appear line/count based. What address identifies a fact within a multi-fact entry, and does backward distance count lines, entries or facts?
4. **Genesis and kernel circularity:** segment 0 contains kinds/rules/seal/fingerprint/count, and the kernel fingerprint is segment 0's seal; the seed hash is also agreed before reading. Which exact digest binds seed, segment-0 bytes, completed rule state and working-log preamble? How are version changes represented?
5. **Incremental rule activation:** “rules take effect from the line after declared” means the partial segment can be parsed under incomplete policy. Which minimal rules are fixed in seed so an early declaration cannot exploit absence of a later rule? Does self-reread accept or reject rules that change interpretation of prior lines?
6. **Six-bit context derivation:** frame/world, sign/substance and self/other are said to derive from kind and roles (and ownership/containment). What are the total functions, precedence rules and behavior for unknown/ambiguous kinds or changing ownership? Which of the 75 cases fail, if any?
7. **ASCII value/canonical grammar:** field letters carry five bits and use case to delimit values, while head mode also uses case and some values may be quoted text or hashes. The exact treatment of zero, leading zeros, signed values, Unicode, empty fields, overflow, and malformed capitalization needs a grammar and vectors.
8. **Phase/modality glyph table:** the text says two glyphs encode 64 combinations, while the table's columns are phase/modality mixtures. Confirm mapping for all 8×8 pairs and define how empty/duplicate word cells parse, especially where several names share a position.
9. **Flow direction and accounting:** section 7.1 calls subject credited and object debited; the purchase sample appears to say supplier → you for electricity and you → supplier for money. The chosen debit/credit convention and its relation to ordinary source/sink language should be explicit.
10. **Conservation boundary:** a flow is balanced “by construction,” but what does that mean across multiple units, external source/sink objects, losses, transformations, estimates and corrections? The archetypes include generation/loss and multi-leg compounds; their conservation equations need stating.
11. **Containers and authority:** a permission can be non-transitive unless delegated and scoped down where stated. How do inheritance, delegation, revocation and temporal scope compose? What exactly is a “crossing” for authorization?
12. **Late entries, corrections and time-relative views:** log order is absolute while occurrence time is a claim/view. How do future/out-of-order events amend state, and which frame/domain/register version governs an old event when a domain declaration changes?
13. **Pack semantics:** atomic adoption by hash is asserted, but packs can build on packs and local AMENDs. Define conflict detection, signatures/trust, dependency closure, revocation and behavior when a pack is unavailable.
14. **Security model:** a reader and writer are distinguished conceptually, but key binding, signature verification and cryptographic authority are less developed in this paper than in the prior kernel/authority design. What is fixed kernel behavior versus a pack rule?
15. **Lossless export claim:** “within BitLedger limits” is qualified, while transformation, mutual exchange and aggregation have no obvious direct pair codes. Define exact round trips, overflow/rounding, unsupported archetypes and whether export preserves identity/metadata as well as quantities.
16. **Scope of current implementation bugs:** the paper says a second genesis mid-file replaces root and verify misses it. Compare this directly against the checked-out code/tests before treating as a current defect, especially because branch is behind upstream and the paper references a separate corpus/model.

## Suggested discussion order for the later assessment

1. Lock down model/version provenance: which exact document revision supersedes which earlier decisions, and reconcile 74/75 vs 75/75.
2. Nail the normative object model: fact, entry, address, ordering, occurrence time, canonical bytes and hashes.
3. Prove bootstrap and derivability: seed assumptions, segment-0 activation/self-check, and all 3 contextual bits over a traceable corpus.
4. Prove syntax: grammar, complete type matrix, header expansion, malformed input behavior, and conformance vectors.
5. Prove accounting/domain semantics: conservation equations, account direction, archetype mappings, and lossless exporters.
6. Only then compare the proposal with current Rust architecture and plan staged implementation/migration, preserving authority, receipt and correction semantics from the existing design.

## What I understand, for the owner to correct

I understand the paper to be proposing STREAM as a small, stable machine for preserving facts, with a larger vocabulary and application model built as data over that machine. Its central wager is that the universal content of records can be reduced to a few relations and roles, and that most apparent schema belongs in the evolving frame. The short line format is a consequence of this wager: if the frame is complete and positional rules are rigid, the entry itself can omit repeated labels.

The proposal is ambitious in two distinct ways: a self-extending kernel/bootstrap architecture, and a compressed relational notation/accounting model. The paper's own sequence sensibly makes derivability, grammar, archetypes and domain packs prerequisites to rebuilding Rust. I do not yet read its corpus results as proof of the new model: the full 7-bit label recovery, 6-bit context derivation, Books reconstruction and round-trip metrics need their exact inputs and harness before they can support that conclusion.
