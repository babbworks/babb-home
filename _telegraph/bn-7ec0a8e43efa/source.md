# Codeable plan for the unfolding kernel

**Status:** proposed strongest next design, 2026-11-26. This plan consolidates the Unfolding Tree, Unfolding Kernel, Relativity of Data, Big Bang codebook, the later kernel summary, and the operator/MOV explorations. It is a design plan, not a ratified specification or implementation change.

## 1. Aim

Build one deterministic, compact, replayable machine in which:

1. a small public seed defines the reader and a finite instruction model;
2. a distinction tree organizes the possible relation/type coordinates;
3. each relation is an operator with typed operands, a state transition, and testable laws;
4. a log is an ordered trace of accepted operations and recorded refusals;
5. the current state and all views are reproducible folds over the log;
6. compact encodings decode to one canonical representation before integrity checks;
7. specialized indexes make telemetry fast without becoming a second source of truth.

The target is not to claim that all semantics follow from one mark. The target is to make the formal derivation, design choices, and domain interpretations explicit and composable, with no hidden schema or evaluator.

## 2. Design rules

### 2.1 Separate five layers

| Layer | Responsibility | Must be fixed or recorded |
|---|---|---|
| **Seed machine** | Parse canonical bootstrap forms; evaluate a bounded rule language; define equality, ordered addresses, and `step` | Public seed text/hash, evaluator version, conformance vectors |
| **Distinction algebra** | Generate and enumerate relation/type coordinates from named operations | Operation definitions, rewrite/equivalence rules, derivation trace |
| **Relation semantics** | Define operands, guards, state effects, refusals, corrections, and invariants | Versioned semantic table and test vectors |
| **Interpretation packs** | Name kinds, units, domains, labels, policies, and export mappings | Content hash, author, adoption address, effective version |
| **Encoding and runtime** | Read text/packed forms, update projections, seal segments, serve views | Decoder version, canonicalization rules, benchmark results |

An item is tagged as **derived**, **stipulated**, **domain interpretation**, or **measured**. “Forced” is reserved for a proof from explicitly stated operations and laws.

### 2.2 One canonical semantic record

Use one abstract syntax tree (AST) as the implementation contract. A starting shape is:

```text
Entry = (entry_time, recorder, facts[], evidence_refs[])
Fact  = (relation, direction, modality, phase, role_mask, role_values, qualifiers)
Roles = subject?, object?, kind?, measure?
```

Entry time is shared by its facts unless a fact explicitly supplies a time. Evidence, recorder identity, and confidence are not inferred from the verb. Encoding mode (full line, header row, binary) is not part of fact meaning.

The six stored type bits are provisionally:

```text
relation: 2 | direction: 1 | modality: 1 | phase: 2
```

The three context bits—frame/world, sign/substance, and self/other—are a derived semantic coordinate, not silently assumed fields. Define a total, deterministic function:

```text
derive_context(kind_definition, role_values, log_frame) -> Context | Ambiguous | Invalid
```

No label lookup or wall-clock heuristic may participate in this function. Each valid fact must either derive one context or produce a specified refusal/unknown result. Until this is proven on the corpus and edge cases, retain the full context in the reference AST and do not freeze the 6-bit wire form.

## 3. Seed machine and genesis

### 3.1 Fixed reader contract

The seed fixes only the irreducible **activation machinery**—the smallest reader state from which later operations can be proposed, checked, affirmed, and activated:

- canonical bootstrap syntax and byte framing;
- symbol equality, sequence order, and stable log/fact addresses;
- a minimal distinction/state constructor, composition, and the deterministic evaluator for those constructors;
- a rule-candidate form, a fixed check/affirmation procedure, and the rule that activation takes effect only after affirmation;
- `step(state, operation)` and the fold rule for operations already understood;
- a bounded rule-expression language that later activations can extend (no arbitrary native code in the log);
- a seed identifier, canonicalization rule, and conformance vectors;
- the integrity profile used for counts, fingerprints, and hash chaining.

This is the explicit machine that the design starts from. It does not preload the complete STREAM vocabulary or all final relation meanings. “Unmarked state” means its empty formal state `S₀`; it is not a claim about metaphysical nothingness.

### 3.2 Bootstrap sequence

Use a staged, non-circular reader sequence. The log is not merely a payload interpreted by a complete preloaded kernel: each successful activation expands the reader's active knowledge under the evaluator it already has.

```text
load and identify the seed
K := minimal seed knowledge; S := empty state; address := first
read the first distinction/boundary under seed grammar
propose a rule or operation as a canonical expression
execute/check it using only currently affirmed operations
record the check and affirmation under the current rules
activate the new rule at the following address
repeat: later operations may now use the expanded rule set
check count and seal
replay Segment 0 under the completed active rule set K
run positive and negative conformance vectors for K
open a working log with exactly one Genesis record
```

Segment 0 grows by proposal, check, affirmation, and activation. The first proposal cannot depend on a rule not yet affirmed; later proposals may depend on earlier activations. The final replay checks the completed sequence under the final rule set, without letting later declarations change how earlier bytes were parsed. Genesis is not permitted in Segment 0 and may occur only as the first entry of a working log.

### 3.3 Genesis as an atomic bootstrap constructor

Define one fixed `GENESIS(log_id, roots, clock, timezone, seed_hash, policy_hashes)` constructor. It is accepted only as the first entry under the seed's bootstrap rule. Its semantics atomically establish:

1. the log boundary and identity;
2. root principal(s), with a stated single-root or threshold policy;
3. clock provenance and timezone;
4. the initial capability to administer this log;
5. the seed and initial policy/pack versions.

The constructor lowers deterministically into the ordinary `in`, `is`, and `may` state projections. Root trust is a declared convention at the seed boundary, not a theorem of the distinction algebra. The first recorder must be one of the stated roots; no later Genesis may replace them.

### 3.4 Minimal reader and the knowledge/world split

Yes, a reader is required. Any process that consumes bytes must already have enough machinery to distinguish symbols, parse a starting grammar, compare identifiers, and execute steps. The intended minimum is an interpreter for a tiny activation language, not an empty machine or a reader that already knows every final STREAM operation. It can be written in Rust, Python, C, or another language; those are implementations of the same seed contract.

Keep two states separate:

```text
K = active interpretation knowledge (grammar version, affirmed operations, type map, kind rules, policies, packs)
S = interpreted log/world state (memberships, claims, permissions, flows, plans)
```

Segment 0 grows `K` through proposal, execution/check, affirmation, and activation. Genesis initializes `S` under the completed `K`. Later declarations can advance `K` at explicit addresses, while ordinary facts update `S` using the interpretation effective at their addresses. The evaluator and affirmation rule stay fixed within a seed version. That gives the reader new vocabulary and policies and lets it derive new contextual mappings, without silently changing how old bytes were parsed.

A minimal reference loop is:

```python
def build_kernel(seed_bytes, segment0_bytes):
    seed = verify_seed_hash(seed_bytes)
    machine = SeedMachine(seed)          # fixed parser + tiny activation evaluator
    k = machine.minimal_knowledge()

    records = machine.decode_segment0(segment0_bytes)
    for address, record in enumerate(records, start=1):
        machine.require_bootstrap_form(record)
        machine.require_valid_under_prefix(k, record, address)
        outcome = machine.execute_or_check(k, record)
        machine.require_affirmed(outcome, record)
        k = machine.activate_after(k, record, address)  # applies from address + 1

    machine.verify_segment_seal(segment0_bytes, records)
    machine.require_all_valid_under_final_rules(k, records)
    machine.require_conformance(k, seed.vectors)
    return Kernel(seed=seed, knowledge=k, machine=machine)

def open_log(kernel, genesis_bytes):
    genesis = kernel.machine.decode_genesis(genesis_bytes)
    kernel.machine.require_genesis_as_first_log_entry(genesis)
    kernel.machine.require_recorder_is_root(genesis)
    return kernel.machine.lower_genesis(genesis)  # initial world state S

def append(kernel, state, encoded_fact):
    fact = kernel.machine.decode_canonical_fact(encoded_fact)
    address = kernel.machine.next_address(state)
    fact = kernel.machine.resolve_references_and_address(fact, address)
    result = kernel.machine.step(kernel.knowledge_at(address), state, fact)
    return record_outcome_and_update(state, result)
```

This is pseudocode for the contract, not a claim that the unfolding reader is implemented. The key operation is not “read a complete rulebook”; it is “evaluate a candidate using current rules, record its successful affirmation, then make it active for what follows.” In production, a refused proposal is recorded as a refusal outcome but does not change `K` or `S`. The real implementation must also verify canonical bytes, addresses, hash chains, recorder authority, retries, and segment boundaries.

### 3.5 What bootstrapping can teach the reader

Bootstrapping can teach the reader through operations that successfully execute under current knowledge and satisfy the seed's affirmation condition. It can add new kind definitions, labels, units, role constraints, relation policies, domain mappings, thresholds, and bounded validation rules. Once activated, these can be operands and rules for later operations. In that practical sense, the reader evolves its *knowledge environment* as the log unfolds: the log is the witnessed sequence by which its model becomes more articulated.

A successful execution is not automatically a proof of universal validity. The affirmation record must say what succeeded: a finite example, exhaustive check over a declared finite domain, invariant-preservation proof checked by the seed, or an authorized governance decision. These evidence classes must not be conflated. For mathematical or kernel-level activation, prefer a small proof checker or exhaustive finite checker; a single successful example establishes only that example.

There is a hard boundary: data cannot make a fixed evaluator execute a genuinely new primitive unless the evaluator already has a construct for interpreting or composing it. New relations can unfold from combinations of known constructors if the seed language can express and check them. If a future kernel needs new syntax, a new evaluator primitive, or an affirmation rule outside the bounded language, publish a new seed/reader version, identify it by hash, and transition explicitly at a segment boundary. Keep old readers and logs valid under their original seed. This is controlled evolution, not creation of an interpreter from literal nothing.

## 4. Relation operators

The relation family selects an operation; roles supply operands. The direction bit is interpreted by the family. Use the following codeable defaults, subject to the small operator table being frozen before implementation:

| Operator | Signature and direction | State effect | Invariant / refusal |
|---|---|---|---|
| `IN` | `(subject, object)` where subject is member and object is boundary; `into` opens membership, `out` closes the matching membership | Append membership edge with effective interval and provenance | No unmatched close; cycles refused where the kind declares acyclic containment; overlapping membership allowed only by declared policy |
| `IS` | `(subject, kind, measure)`; `into` asserts a value, `out` supersedes/withdraws a named prior assertion | Append immutable claim; derived Register resolves active claims under the kind's conflict rule | No overwrite; single-valued kinds reject or expose conflicting active values; every supersession names its target |
| `MAY` | `(subject principal, object action/scope, kind policy)`; `into` grants, `out` revokes a named grant | Append grant/revocation edge with delegability, scope, expiry, and root path | No implicit transitivity; delegation cannot exceed its grant; revocation behavior for descendants is explicit |
| `TO` | `(subject anchor account, object counterpart, kind unit, measure q)`; `out` means subject→object, `into` means object→subject | Apply paired signed postings to both accounts | `q` is exact and nonnegative; postings balance per transaction, book, and unit; external source/sink or conversion is explicit |

These defaults make the glyph direction operational. They also make the `to` convention explicit: direction is relative to the subject anchor, so the subject/object ordering is stable and the sign is not guessed from account names.

### 4.1 Modality, phase, and evidence are separate

- **Modality `fact/possible`:** a factual claim enters the actual-state projection; a possible claim enters a planning/forecast projection and does not silently change actual balances or authority.
- **Phase `instant/begin/end/sample`:** temporal shape only. `sample` means an observation at a point in an ongoing series; it does not mean “knowledge” generally.
- **Evidence/quality:** measured, estimated, asserted, settled, disputed, or unknown. This is a separate qualifier/claim state. `~` may encode a common estimate case but must not collapse epistemic status into phase.

Specify a legality matrix for every `relation × direction × modality × phase`. Invalid combinations receive deterministic refusals. If every combination is to remain syntactically valid, define the exact neutral semantics of otherwise uncommon cells.

### 4.2 Mathematical checks

For the proposed form algebra, define its carrier, operations, and laws explicitly. For each operator, separate algebraic laws from domain policy:

- `IN` as set inclusion obeys reflexivity, transitivity, and antisymmetry only if entities are represented as forms or the containment relation is constrained accordingly.
- `IS` valuations form a partition only for kinds declared single-valued, at one effective time and frame.
- `MAY` is evaluated from active grants and explicit delegation/revocation rules; no general permission-transitivity law is assumed.
- `TO` obeys `Δh = Bq`; `1ᵀΔh = 0` only for internal transfers over a closed boundary and compatible units.

The Unfolding Tree is retained as a finite derivation proposal. Each edge in it must carry: input expressions, operation, rewrite rule, output expressions, equivalence class, confidence status, and the semantic mapping (if any). The tree's generation of a count is reported separately from the interpretation of the resulting leaves.

## 5. State machine and log behavior

Use one canonical history and one deterministic fold:

```text
S₀ = empty state
Sₙ₊₁ = step(K, Sₙ, factₙ)
S_A = fold(step(K), S₀, canonical_log_prefix(≤ A))
```

The state may expose specialized projections—structure, Register, authority, Books, planning, evidence—but these are indexes over the same accepted facts, not separately authoritative stores. `step` returns either:

```text
Accepted(new_state, derived_delta)
Refused(reason_code, evidence_context)
```

The journal records the submission outcome, including refusals, so retries and producer gaps remain explainable. A refusal never applies the refused semantic fact. Retries are idempotent by a fixed submission key; two intentional equal facts with distinct keys remain distinct occurrences.

## 6. Encoding and integrity

### 6.1 Canonical-first rule

Implement the semantic AST and canonical full-line text first. Then add encodings only as decoders/encoders around it:

```text
decode(any_spelling) -> AST
canonicalize(AST) -> canonical bytes
hash(canonical bytes) -> commitment
```

Every header row or binary record must decode byte-for-byte to the same canonical entries. Hash only canonical entries. Keep role order fixed, declare exact numeric scales, and make missing, estimate, text/hash, and reference encodings unambiguous. Store field and label definitions in content-addressed packs with explicit adoption/version history.

### 6.2 Identity and addressing

Assign a stable address to every entry and fact from `(log, segment, sequence, fact_index)`. Names are mutable `is` claims; they do not define identity. Backward-distance notation may be a compact encoding of an address, but its absolute resolved address is part of the AST. An index may accelerate lookup; the index is disposable and must rebuild from the log.

### 6.3 Integrity boundary

Specify canonical bytes, count, segment fingerprint, chaining, and signature/identity binding independently. A hash chain detects byte changes relative to a trusted commitment; it does not establish who authored an entry or whether its claim is true. Those rely on recorder authentication, grants, evidence, and trust policy.

## 7. Performance model

The correctness definition is full replay. The fast path is incremental application of the same deterministic deltas:

```text
projectionₙ₊₁ = apply_delta(projectionₙ, factₙ)
```

Checkpoints/caches are disposable and validated against replay or commitments. Expected costs should be stated by operation and data structure, not called “O(1)” globally. A finite relation dispatch can be constant-time; key lookup, authority ancestry, containment roll-up, canonical hashing, and field decoding have separate costs.

Benchmark in this order:

1. canonical JSON v1 baseline from the current repo;
2. canonical full-line v2 encoding;
3. compact row/header form;
4. packed binary form, only after exact round trips;
5. warm incremental projections versus cold full replay.

For each, measure bytes per semantic fact and per batch, decode/append throughput, p50/p95/p99 latency, memory/index size, replay time, and correction/late-entry cost. Report token counts separately from byte counts. Include telemetry-heavy, nested-agent, finance, mixed-unit, offline/retry, and correction workloads.

## 8. Work sequence and release gates

### Stage A — freeze the semantic workbook

Deliver a machine-readable table for all 4 relations × 2 directions × 2 modalities × 4 phases, including role signature, guards, effect, refusal, evidence behavior, and examples. Mark any unsupported cell. Resolve the relationship between phase and direction; keep sample separate from epistemic quality.

**Gate:** no cell is ambiguous; each has a deterministic evaluator rule.

### Stage B — formalize and enumerate the tree

Write the primitive terms, operations, equations/rewrite rules, equality notion, and bounded derivation depth. Generate the tree and report duplicates, inaccessible leaves, and changes under alternative operation orders. Map leaves to operator codes in a separate table.

**Gate:** every “forced” edge has a proof relative to stated axioms; all other edges are honestly marked as design choices.

### Stage C — audit corpus and roles

For every one of the 75 corpus facts record source, semantic AST, six bits, three derived bits, derivation trace, full-position mapping, and round-trip result. Resolve the 74/75 versus 75/75 reports. Test the four-role mapping against each relation signature and add counterexamples.

**Gate:** the 6-bit/context derivation is total and unambiguous for the corpus, or the format retains explicit context bits / revises its claim.

### Stage D — write seed and executable reference

Implement the fixed grammar, bounded evaluator, Genesis rule, `step`, refusal codes, canonicalizer, seal verifier, and full Segment 0 replay. Prefer two independent readers (small Python oracle plus Rust implementation) before treating test vectors as self-confirming.

**Gate:** both readers agree on all valid and invalid conformance logs, including first-entry/genesis attacks, mid-log genesis, bad authority, malformed seals, unknown codes, and contradictory declarations.

### Stage E — implement semantic projections

Implement one canonical log fold and materialized projections for structure, Register, authority, Books, possible/planning state, and evidence. Corrections and revocations are append-only transitions. Ensure caches rebuild exactly.

**Gate:** replay and incremental updates produce byte-identical canonical projection snapshots after every prefix.

### Stage F — add compact encodings

Specify full-line grammar, role mask, base-32 fields, addresses, headers/rows, and binary framing. Generate conformance vectors from the canonical AST; expand all modes before hashing.

**Gate:** zero round-trip mismatches across generated edge cases and the corpus; no encoding-only distinction changes semantic identity.

### Stage G — benchmark and domain trials

Benchmark against v1 and trial farm, workshop, agent-operator, and invoice/accounting packs. Include units, boundary crossings, external sources/sinks, estimates, corrections, permission revocations, and offline duplicate uploads.

**Gate:** publish methodology and raw workload counts. Make performance claims only for measured dimensions; adopt the compact form only if it improves the target workloads without weakening auditability.

### Stage H — migrate or retain as a parallel kernel

Only after gates A–G decide whether the unfolding kernel replaces, imports into, or remains parallel to v1. Publish a deterministic converter and preserve original bytes/evidence. Never reinterpret a v1 log under v2 without an explicit migration frame.

## 9. Immediate authoring tasks

1. Produce the operator-cell workbook and the exact type-coordinate map.
2. Produce the derivation calculus and an enumerator, including an explicit proof-status label on every tree edge.
3. Produce the 75-entry audit with separate columns for full-position verb recovery, context derivation, and round trip.
4. Produce a seed language and fixed bootstrap grammar; decide Genesis and root policy explicitly.
5. Produce AST, canonical text grammar, and generated valid/invalid vectors.
6. Only then start the Rust v2 reader and telemetry benchmarks.

## 10. Recommendation

Proceed with the unfolding kernel as a **small abstract machine over relation operators**, not as a direct replacement for the current kernel yet. Keep the distinction tree as the candidate generator, make operator signatures and state transitions the executable contract, treat the four containers as rebuildable projections, and make canonical AST semantics independent of compact spelling. This preserves the strongest parts of the work while giving each mathematical, semantic, encoding, and performance claim a concrete test.

## 11. Candidate improvement backlog

These are proposed model refinements to consider before freezing Stage A/B. They are backlog items, not yet normative operator rules.

### BKL-01 — Typed state deltas

Define `Delta` as a tagged algebraic diff rather than an opaque summary:

```text
Delta = {
  structure: { opened_intervals, closed_intervals },
  register:  { added_claims, superseded_claims, new_resolution_states },
  authority: { grants, revocations, expirations },
  books:     { postings_by_unit_and_account },
  planning:  { added, amended, withdrawn },
  audit:     { accepted_attempts, refusals, retry_keys }
}
```

Each accepted transition returns `(new_state, delta)`; replay applies the delta to each projection. Speculative checks may use a validated inverse or a disposable snapshot, but the authoritative append-only log is never undone.

**Acceptance condition:** after every prefix, applying accumulated typed deltas yields the same canonical projections as full replay. Each delta identifies the exact fact/address and has a well-defined apply precondition.

### BKL-02 — Explicit Register resolution states

For each `(entity, kind, frame, effective_time)`, define a resolution value such as:

```text
Active(value, claim_address)
Superseded(claim_address, by_address)
Withdrawn(claim_address, by_address)
Conflicted({claim_addresses})
Unknown
```

Do not select a winner by arrival order where the kind is single-valued. Supersession must name the claim it affects; concurrent incompatible claims remain visible as conflict.

**Acceptance condition:** concurrent, late, duplicate, withdrawn, and superseding claims resolve identically in replay regardless of cache/index order.

### BKL-03 — Capability subsumption and revocation graph

Represent a grant as:

```text
g = (principal, action_set, scope, valid_from, valid_until,
     delegable_depth, parent_grant)
```

Define child subsumption `g_child ⪯ g_parent` by action subset, nested scope, contained validity interval, and strictly smaller remaining delegation depth. Specify root grants, expiry, explicit deny policy if any, and whether revoking a parent invalidates descendants. Use the grant ancestry graph for replay-deterministic authorization.

**Acceptance condition:** the relation is a verified partial order where intended; all delegation and revocation outcomes are independent of arrival/cache order and have traceable root paths.

### BKL-04 — Separate containment topology from temporal membership

Represent two related structures:

1. structural containment edges (member/boundary identity and topology; acyclicity or partial-order constraints apply only where declared);
2. temporal membership intervals `[t_open, t_close)` with open, close, and reopen events.

Closing an interval must not delete the edge identity or historical topology. Historical point-in-time queries use intervals; roll-ups use the declared structural graph plus the query's effective time.

**Acceptance condition:** close/reopen, nested membership, cycle, and historical roll-up vectors preserve both topology and temporal history.

### BKL-05 — Per-unit Books and explicit boundary flows

For each unit `u`, maintain an exact integer or fixed-scale vector `h⁽ᵘ⁾ ∈ ℤⁿ`. Never sum different units into one conservation equation.

- Internal transfer within boundary `B`: `Σᵢ∈B Δhᵢ⁽ᵘ⁾ = 0`.
- Boundary crossing: the net change inside `B` equals the explicit signed crossing flow.
- Conversion/exchange across units: a linked multi-fact bundle records each unit leg and its declared ratio; no cross-unit conservation sum is implied.

**Acceptance condition:** exact arithmetic, multi-unit, internal, external, conversion, generation, and loss examples have deterministic balanced postings and explicit boundary accounts/legs.

### BKL-06 — Refusal as a first-class transition

Model refusal in the fold explicitly:

```text
step_refusal(K, S, attempt, reason) -> (S', refusal_delta)
```

For every domain projection `P` (structure, Register, authority, Books, planning):

```text
P(S') = P(S)
```

Only audit/refusal state and idempotency/retry tracking advance. The refusal includes the attempted fact digest, recorder, reason code, and relevant rule/version address; retrying the same submission returns the same outcome.

**Acceptance condition:** conformance vectors show that malformed, unauthorized, conflicting, and invariant-breaking attempts never alter domain projections, while the refusal trace is durable and deterministic.

### Backlog ordering

Incorporate these into the Stage A semantic workbook before it is frozen. Formalize their laws and partial orders in Stage B. Check refusal and projection invariants in Stage D, and typed-delta equivalence plus the Register/Books behavior in Stage E. Keep all six marked **proposed** until their signatures, policies, and edge cases are accepted.

## 12. Unratified implementation suggestions from Grok

These suggestions were shared for consideration in later design dialogues. They do not approve or replace the sequence in Section 8.

### Proposed ordering

1. Freeze an operator/coordinate workbook, including invalid combinations and refusal codes; keep evidence quality separate from phase.
2. Formalize and enumerate the distinction tree with every step graded as derived, assumption-dependent, or empirical.
3. Audit the 75-record corpus for AST construction, mapping, context derivation, and round trips before fixing wire widths.
4. Build a minimal activation seed plus an independent Python oracle and Rust reader; validate Segment 0 replay and attack cases.
5. Implement typed deltas and refusal invariants; compare full replay with incremental projections; then add canonical text, compact rows, and binary forms; benchmark before optimizing.

This mostly aligns with Stages A–G above. The suggestions sharpen the Stage A refusal table, the Stage D dual-reader idea, and the Stage E typed-delta backlog. Treat “Genesis at address 0” in the suggestion as “first logical entry”; physical STREAM addresses start at `1:1` in the current format, so the seed must define its address convention without ambiguity.

### Language and low-level optimization suggestion

For an eventual implementation, keep the AST, evaluator, guards, canonicalizer, and projections in portable safe Rust first. Consider `core::arch::asm!` or external assembly only after a representative benchmark identifies a specific hot loop. If added, gate it by target/feature, retain a pure Rust fallback, and compare both implementations on identical conformance vectors and workloads.

This is a sensible optimization policy, not a current implementation task. Assembly should not be part of the semantic seed: the seed defines behavior, while machine-specific code is an implementation that must refine that behavior.

### Derivation questions to carry into the next dialogue

- The equations `cross(cross(x)) = x` and `call(call(x)) = call(x)` do not alone define the types of their operands, Cartesian product semantics, or the mapping of product cells to STREAM relation names. The formal calculus must include those signatures and the interpretation map.
- “Cross each relation” needs a precise operation that yields two act modes; involutive crossing by itself says the second crossing returns the original operand. The mapping of the eight modes to OPEN/COMMIT, CREATE/AMEND, GRANT/REVOKE, and BIND/ACK is a proposed seed convention unless separately derived.
- Re-entry producing oscillation does not by itself establish exactly four phases or their orthogonality. Define the state space and transition function that yield instant/begin/end/sample, or grade the four-phase partition as a modeling convention.
- The four role positions need an explicit derivation/signature argument. A Cartesian product can produce four combinations, but does not automatically make those combinations subject/object/kind/measure.
- Keep the source's grades visible while testing them. “FORCED” should mean a proof from the formal axioms; “STRONG” should name its interpretive commitments; “SOFT” should name the falsifying test. Corpus success supports coverage, not by itself a universal derivation.

**Status:** proposed sequence and proof questions only. No stage is marked approved by this note.
