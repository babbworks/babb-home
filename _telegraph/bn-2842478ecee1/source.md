# Process log: the seed boundary

Status: in progress. Candidate analysis and an exploratory toy probe; no production code or kernel descriptor changed.

## 2026-11-26 18:58 UTC — resume point

**Task state carried forward.** STREAM work resumes at the question: what must be present before a reader can turn the first distinction into an ordinary, meaningful record? The long-term goal remains a generated relational matrix, but the immediate test is the dependency boundary from empty log to first accepted event.

**Working constraints.** Keep the mark/boundary ambition. Do not call an engineering convention a mathematical consequence. Do not equate an enumerated coordinate with an established semantic relation. Maintain raw chronological notes in this folder.

## 2026-11-26 19:00 UTC — read repository state

**Commands:**

```text
git status --short
git branch --show-current
git log -8 --oneline --decorate
find docs/creation -maxdepth 4 -type f
```

**Observed:** current branch is `claude/stream-logging-handover-5juejo`; HEAD is merge `e5bbd79`. There are already untracked `docs/creation/review/` notes and `docs/overview/current-design-vision.md`. Leave those files untouched. The review sequence includes a bootstrap transcript, a seed reduction, and a 128-coordinate proposal; the process log is a new record of what is checked next, not a rewrite of those candidate documents.

**Read:** `README.md`, `docs/creation/README.md`, `docs/creation/review/05-foundations-and-minimal-bootstrap.md`, `12-codeable-unfolding-kernel-plan.md`, `15-candidate-seed-language-and-activation.md`, `16-seed-dependencies-and-bootstrap-transcript.md`, `18-seed-reduction-against-the-transcript.md`, `19-generative-world-model-and-matrix.md`, and `spec/kernel.descriptor`.

**Observation:** the existing repository already has an operational Rust kernel and log, while the mark-to-seed system remains a design proposal. The current `kernel.descriptor` begins with concrete line grammar, canonical JSON, an eight-bit verb/phase scheme and genesis rules. It does not contain a generative mark calculus or an in-log evaluator that grows those semantics.

## 2026-11-26 19:02 UTC — inspect executable genesis path

**Files read:** `crates/stream-kernel/src/entry.rs`, `crates/stream-kernel/src/verb.rs`, `crates/stream-log/src/lib.rs`, and `crates/stream-log/src/store.rs`.

**Observed in code:** `Entry::check` enforces syntax and payload keys. For genesis it checks that the first root in the payload equals `rec`. `Log::init_store` writes the preamble plus one `OPEN kind=genesis` entry, then reopens the store to derive state. `Log::open_store` parses the preamble and folds entries. `Log::validate` rejects caller-supplied OPEN and manages authority for later entries. The Rust API accepts a `Genesis` object supplied by its caller.

**Important boundary:** equality between genesis `root` and `rec` is an internal consistency rule. It does not, by itself, authenticate that root or prove legitimate authority. Trust in the initial root comes from the caller/host or a future integrity profile. The distinction is sharper than the phrase “genesis affirms its own root.”

## 2026-11-26 19:03 UTC — provisional minimum decomposition

The candidate machine has at least two state layers:

```text
R = fixed reader contract (bytes/framing, grammar, identity, evaluator, trust profile)
K_n = definitions and operations effective at accepted prefix n
S_n = interpreted domain state at accepted prefix n
H_n = immutable event/audit history through n
```

The transition is not `S <- meaning(event)` in isolation. A codeable form is:

```text
decode_R(bytes) -> event | malformed
evaluate(R, K_n, S_n, event, trust_evidence) -> accepted(delta) | refused(reason)
H_{n+1} = H_n ++ [event, outcome]
K_{n+1}, S_{n+1} = apply accepted delta, or remain K_n, S_n on refusal
```

The fixed reader must already possess a metalanguage to parse and evaluate any definition that later changes K. Therefore bootstrapping can add knowledge within that metalanguage; it cannot create the ability to interpret arbitrary new forms from literal unmarkedness. A new primitive evaluator behavior requires a new reader/seed version or a more expressive fixed evaluator.

## 2026-11-26 19:04 UTC — what is derived versus stipulated

| Candidate result | Standing at this point |
|---|---|
| `[]` is the empty sequence; appending produces a successor prefix | Definition once sequence semantics are chosen |
| A serial address can identify a position in that sequence | Requires an address representation and equality; not entailed by a boundary alone |
| Replaying a deterministic `step` over a prefix gives a reproducible state | Theorem from the specified fold and deterministic step |
| A root's assertion that it is root authenticates itself | False without an external trust/signature premise |
| A proposed rule becomes effective at the next position | A useful non-retroactivity convention; must be stipulated and tested |
| A candidate rule parses/checks under a fixed rule language | Depends on the reader's preloaded grammar/evaluator |
| `cross`, `call`, `combine`, `re-enter` generate a meaningful matrix | Not yet established; needs exact carrier, operation definitions, equations and interpretation map |
| The 128 integer addresses have unique bit strings | Combinatorial fact after selecting seven binary axes and an ordering |
| Each address has a unique relational meaning | Not established by enumeration; requires signatures, interpretation and discriminating witnesses |

**Reduction warning:** minimum size is undefined until cost is named. A byte-minimal seed, a smallest trusted implementation, a smallest primitive set, and a smallest total trust/evaluator contract are different optimization problems. The probe below checks semantics of one candidate, not minimality.

## 2026-11-26 19:05 UTC — probe started

Question: can the same fixed reader admit new relation labels in a prefix-safe sequence while keeping a refused pre-activation use out of domain state? What did the reader have to know before the first event?

Candidate deliberately narrow: a fixed toy meta-language recognizes OPEN, PROPOSE, AFFIRM, ACTIVATE, FACT; the fixed evaluator already knows family `IN`. A proposal may bind a new code to that family. This tests staged vocabulary, not derivation of `IN` or arbitrary executable rules.

The root is passed to the toy reader out of band. This is deliberate: it tests the honest boundary around authority rather than letting genesis invent its own trust.

## 2026-11-26 19:06 UTC — probe result

**Command:**

```sh
python3 docs/creation/process/probes/seed_transition_probe.py
```

**Expected observable sequence:**

```text
seed-transition-probe: exploratory, not conformance
fixed knowledge: framing, meta-operations, root trust, IN semantics
learned data: relation code r:inside -> fixed IN family
1: OPEN -> ACCEPTED
2: PROPOSE -> ACCEPTED
3: AFFIRM -> ACCEPTED
4: FACT -> definition is not effective at this address
5: ACTIVATE -> ACCEPTED
6: FACT -> ACCEPTED
assertions: refused pre-activation fact changed no semantic facts
assertions: activation at 5 is effective from address 6
assertions: genesis cannot establish its own root in this trust profile
```

The probe's assertions check these three properties. It is not a conformance test for STREAM; the code intentionally supplies all of the evaluator behaviors listed above.

## 2026-11-26 19:07 UTC — inference and next action

**What the probe supports:** the reader/knowledge dialogue is codeable as a fixed interpreter plus prefix-versioned knowledge. It supports controlled semantic expansion without reparsing the past under future rules. It does not show the interpreter emerges from the mark; it assumes canonical framing, meta-operations, an `IN` evaluator, root trust, and refusal/audit behavior.

**Smallest honest path to one ordinary fact under this candidate:**

1. Instantiate an identified reader with a fixed grammar/evaluator and an explicit trust input.
2. Admit `OPEN(genesis)` as the first durable event, or define an equivalent external log envelope.
3. If semantics are to be learned in-log, record a definition proposal, a specified check/affirmation, and activation effective from the next address.
4. Submit a typed ordinary fact using that active definition.
5. Append the outcome; on refusal, do not mutate domain projections.

If the goal is only to write the first ordinary event using the current hard-coded Rust meanings, steps 3 and 4 may collapse to one `NOTE`/`OBSERVE` record after genesis. That is a smaller implementation path but gives up the claim that the first relations themselves are unfolded from the log.

**Next executable slice:** encode this toy trace in a tiny Rust/Python-independent conformance-vector format and compare the current `Log` behavior with the staged-definition candidate. The first code change should not add a new production verb. It should answer whether the current kernel has any representation for “proposed but inactive” knowledge and activation effective at n+1; if not, record that gap before designing the mechanism.

**Open question retained:** can the mark/boundary algebra define a formal carrier and constructors that produce the reader's expression language, or does it only classify expressions after a reader is already fixed? Resolve this with a finite term algebra and explicit interpretation function in the next process entry.

## 2026-11-26 19:08 UTC — Rust replay probe

Question: does the existing log reader enforce “genesis is the first event,” or does it only require that replay produced at least one entry?

**Probe files:** `probes/Cargo.toml`, `probes/Cargo.lock`, and `probes/src/main.rs`. The Rust probe builds a `MemStore` containing the correct preamble and one parseable ordinary `CREATE` entry, but no genesis, then calls the public `Log::open_store` API. It does not edit production code.

**Command:**

```sh
cargo run --offline --manifest-path docs/creation/process/probes/Cargo.toml
```

**Raw result:**

```text
open-without-genesis: ACCEPTED entries=1 log_id="" roots=[]
```

**Source cross-check:** `Log::open_store` parses each line and calls private `apply`; after all segments it checks only `log.entries.is_empty()`. The replay path does not call `Entry::check`, and `apply` treats genesis as a state-setting case without requiring it to be the first or only genesis. The probe therefore confirms at least the missing-first-genesis condition. It also exposes that the returned log has an empty ID and root set.

**Interpretation:** genesis ordering and presence are not consequences of the mathematical seed proposal; they are reader invariants that the current replay implementation intends to enforce only partially. This is a concrete codeability issue independent of whether the primitive derivation is accepted. It is not evidence for or against the generative matrix.

**Next implementation slice, pending design approval of invariants:** add replay conformance vectors for (a) no genesis, (b) ordinary event before genesis, (c) duplicate genesis, (d) malformed payload that parses canonically but fails `Entry::check`, and (e) valid genesis followed by a valid ordinary event. Then make replay reject invalid prefixes and prove the existing valid corpus still opens. Specify which genesis fields are structural and which trust evidence is external before changing code.

**Raw process note:** `cargo run --offline` compiled the two existing crates and the probe in 7.83 seconds. No production source or descriptor was edited. The generated Python bytecode and Rust `target/` build products are removed before ending this pass; the small probe source and lockfile remain as evidence.
