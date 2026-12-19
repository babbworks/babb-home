# Spec-update coverage matrix · stream · f43a4b4 → 16fab77

Current bundle: `gen-spec-2` · questions: 47 · gate: PASS

## Tabs

| Tab | Disposition | Waiver |
|---|---|---|
| Start | review |  |
| Design | review |  |
| Handbook | review |  |
| Notes | review |  |
| Code | review |  |
| Specification | review |  |
| Visuals | review |  |
| Labs | review |  |
| Docs | review |  |

## Design sections

| Section | Version | State | Reviewed against | Affected by | Questions | Disposition draft |
|---|---|---|---|---|---|---|
| starting-inquiry | v0a | None | gen-spec-2 | — | 3 | rewrite-to-current |
| one-log | v0a | None | gen-spec-2 | — | 2 | rewrite-to-current |
| relativity-of-data | None | proposed | gen-spec-2 | — | 3 | rewrite-to-current |
| kernel-identity | v0a | None | gen-spec-2 | — | 2 | rewrite-to-current |
| entry-grammar | v0a | None | gen-spec-2 | — | 4 | rewrite-to-current |
| verbs-and-phases | v0a | None | gen-spec-2 | — | 3 | rewrite-to-current |
| authority-and-packs | v0a | None | gen-spec-2 | — | 3 | rewrite-to-current |
| the-books | v0a | None | gen-spec-2 | — | 2 | rewrite-to-current |
| integrity-and-replay | v0a | None | gen-spec-2 | — | 3 | rewrite-to-current |
| text-wire-header | adopted | open | gen-spec-2 | — | 3 | rewrite-to-current |
| people-and-agents | None | proposed | gen-spec-2 | — | 3 | rewrite-to-current |
| unfolding-kernel | None | open | gen-spec-2 | — | 4 | rewrite-to-current |
| relations-and-matrix | None | open | gen-spec-2 | — | 4 | rewrite-to-current |
| loom | None | proposed | gen-spec-2 | — | 3 | rewrite-to-current |
| persistent-questions | None | open | gen-spec-2 | — | 5 | rewrite-to-current |

## Questions

| Section | Question | Disposition | Citation |
|---|---|---|---|
| starting-inquiry | Do shorter spellings cost fewer tokens? | open | draft: regrade against gen-spec-2, owner tap |
| starting-inquiry | What does native parsing cost? | open | draft: regrade against gen-spec-2, owner tap |
| starting-inquiry | Which source definition wins where specifications disagree? | answered | gen-spec-2 adopted/frozen f43a4b4 is current; cite spec |
| one-log | How is a view declared so that it can be checked? | open | draft: regrade against gen-spec-2, owner tap |
| one-log | How does state beyond one log work? | open | draft: regrade against gen-spec-2, owner tap |
| relativity-of-data | Do the shared verbs reach other domains? | open | draft: regrade against gen-spec-2, owner tap |
| relativity-of-data | Does a larger frame pay off for readers? | open | draft: regrade against gen-spec-2, owner tap |
| relativity-of-data | Which applications are not folds? | open | draft: regrade against gen-spec-2, owner tap |
| kernel-identity | How does a running log move to a new kernel? | open | draft: regrade against gen-spec-2, owner tap |
| kernel-identity | Is the page sufficient on its own? | open | draft: regrade against gen-spec-2, owner tap |
| entry-grammar | Where do implementation limits belong? | open | draft: regrade against gen-spec-2, owner tap |
| entry-grammar | Which characters are spaces? | open | draft: regrade against gen-spec-2, owner tap |
| entry-grammar | How will other spellings be framed on the wire? | open | draft: regrade against gen-spec-2, owner tap |
| entry-grammar | What replaces SHA-256? | open | typed sha256: digest adopted Card 1; migration still open |
| verbs-and-phases | Do 128 positions cover enough domains? | superseded | 128 positions 96+32 gen-spec-2; rewrite question to 128 coverage |
| verbs-and-phases | Which further families deserve a letter? | open | draft: regrade against gen-spec-2, owner tap |
| verbs-and-phases | Should case say how a value is known? | open | draft: regrade against gen-spec-2, owner tap |
| authority-and-packs | Should acting as root need more than one root? | open | draft: regrade against gen-spec-2, owner tap |
| authority-and-packs | How is a recorder authenticated? | open | Bonjour signed session prototype; provider ingress unqualified |
| authority-and-packs | Should pack conflicts always refuse? | open | draft: regrade against gen-spec-2, owner tap |
| the-books | One person on two machines at once | open | draft: regrade against gen-spec-2, owner tap |
| the-books | Closing without replaying everything | open | draft: regrade against gen-spec-2, owner tap |
| integrity-and-replay | Who witnesses the chain? | open | draft: regrade against gen-spec-2, owner tap |
| integrity-and-replay | More than one writer | open | one-writer-per-board standing; multi-writer unproved |
| integrity-and-replay | Verifying a long history cheaply | open | draft: regrade against gen-spec-2, owner tap |
| text-wire-header | What happens when the time difference overflows? | open | draft: regrade against gen-spec-2, owner tap |
| text-wire-header | How does a header announce its version? | open | draft: regrade against gen-spec-2, owner tap |
| text-wire-header | Which control-character grid is right? | open | draft: regrade against gen-spec-2, owner tap |
| people-and-agents | How is an approval tied to exactly what it approved? | open | draft: regrade against gen-spec-2, owner tap |
| people-and-agents | How do independent organisations reconcile? | open | draft: regrade against gen-spec-2, owner tap |
| people-and-agents | How can people contest a record about them? | open | draft: regrade against gen-spec-2, owner tap |
| unfolding-kernel | Is recursion worth its engine? | open | draft: regrade against gen-spec-2, owner tap |
| unfolding-kernel | When may absence support a conclusion? | open | draft: regrade against gen-spec-2, owner tap |
| unfolding-kernel | What is the smallest bootstrap grammar? | open | draft: regrade against gen-spec-2, owner tap |
| unfolding-kernel | Which mechanisms are fixed? | open | draft: regrade against gen-spec-2, owner tap |
| relations-and-matrix | Can all 128 be inhabited? | open | 96 initiable + 32 secondary; inhabitation evidence partial |
| relations-and-matrix | Can the stored bits recover the context? | open | draft: regrade against gen-spec-2, owner tap |
| relations-and-matrix | What happens across row boundaries? | open | draft: regrade against gen-spec-2, owner tap |
| relations-and-matrix | How do Pairs' account relations map? | open | draft: regrade against gen-spec-2, owner tap |
| loom | Where do rules run? | open | draft: regrade against gen-spec-2, owner tap |
| loom | How much general programming? | open | draft: regrade against gen-spec-2, owner tap |
| loom | Who may adopt an application? | open | draft: regrade against gen-spec-2, owner tap |
| persistent-questions | What stays fixed? | open | draft: regrade against gen-spec-2, owner tap |
| persistent-questions | Does one vocabulary cover real work? | open | regrade against 128/96+32, still empirical |
| persistent-questions | Is the economy real for readers? | open | draft: regrade against gen-spec-2, owner tap |
| persistent-questions | What does a record establish about the world? | open | draft: regrade against gen-spec-2, owner tap |
| persistent-questions | Which bookkeeping entries can be continued? | open | regrade vs accounting kernel/books fold gen-spec-2 |

## Labs

| Lab | Tier | Disposition | Allowlisted | Formal | Status | HTML | Reviewed against |
|---|---|---|---|---|---|---|---|
| 2026-11-24-rust-kernel-peers8862 | B | historical | False | True | open | 0 | None |
| 2026-11-28-header-labs-peers8862 | B | historical | False | True | open | 0 | None |
| 2026-11-28-mark-boundary-peers8862 | B | historical | False | True | open | 0 | None |
| 2026-11-29-unfolding-kernel-muse | synced | historical | True | True | open | 0 | None |
| 2026-11-29-unfolding-replies-peers8862 | B | historical | False | True | open | 0 | None |
| 2026-11-30-primitives-verbs-lineage-muse | synced | historical | True | True | open | 12 | None |
| 2026-11-30-v0-1b-direction-claude | synced | historical | True | True | open | 21 | None |
| 2026-12-01-assemble-on-stream-claude | B | historical | False | True | open | 29 | None |
| 2026-12-01-bundy-interval-reconstruction-codex | B | historical | False | True | open | 3 | None |
| 2026-12-01-mixed-synthetic-stream-workload-codex | B | historical | False | True | open | 0 | None |
| 2026-12-01-stream-alpha-kernel-hardening-reader-experience-claude | B | historical | False | True | open | 0 | None |
| 2026-12-01-v0-1b-reader-authority-fix-claude | B | historical | False | True | open | 0 | None |
| 2026-12-01-v0-1b-reference-reader-claude | synced | historical | True | True | open | 1 | None |
| 2026-12-02-f3-f4-probe-muse | B | historical | False | True | open | 0 | None |
| 2026-12-03-stream-launch-paths-muse | C | link-only | False | True | open | 1 | None |
| 2026-12-04-initialization-logic-and-ledger-codex | B | historical | False | True | open | 0 | None |
| 2026-12-05-initialization-synthesis-and-session-robotics-codex | B | historical | False | True | open | 3 | None |
| 2026-12-06-assemble-worktree-recovery-codex | C | link-only | False | True | open | 53 | None |
| 2026-12-06-initialization-context-and-readiness-probe-codex | C | link-only | False | True | open | 0 | None |
| 2026-12-06-local-worktree-recovery-codex | C | link-only | False | True | open | 0 | None |
| 2026-12-06-reader-and-kernel-worktree-recovery-codex | C | link-only | False | True | open | 0 | None |
| 2026-12-06-replay-experiment-worktree-recovery-codex | C | link-only | False | True | open | 0 | None |
| 2026-12-07-initialization-research-roundup-codex | C | link-only | False | True | open | 0 | None |
| 2026-12-08-v0-1c-prerequisites-claude | B | historical | False | True | open | 1 | None |
| 2026-12-08-v0-1c-reader-unsupported-entries-codex | B | historical | False | True | open | 0 | None |
| 2026-12-08-v0-1c-resource-class-and-account-pair-review-codex | B | historical | False | True | open | 2 | None |
| 2026-12-08-v0-1c2-seed-math-claude | B | historical | False | True | open | 0 | None |
| 2026-12-09-abstract-organization-rule-language-codex | B | historical | False | True | open | 0 | None |
| 2026-12-09-lean-v0-1c-verification-preparation-codex | B | historical | False | True | open | 0 | None |
| 2026-12-09-pairs-and-flow-archetypes-crosswalk-codex | B | historical | False | True | open | 1 | None |
| 2026-12-09-reader-crosswalk-completion-codex | B | historical | False | True | open | 0 | None |
| 2026-12-10-qualified-research-keys-in-concordance-codex | C | link-only | False | True | open | 0 | None |
| 2026-12-10-stream-research-coordination-and-scenario-index-codex | C | link-only | False | True | open | 0 | None |
| 2026-12-12-laws-first-generator-on-seed-a1-phase-relation-coordinate-earn-its-bit-serialisation-workload-claude | B | historical | False | True | open | 0 | None |
| 2026-12-12-legal-corpora-rule-level-breaks-register-canonical-end-state-serialisation-binary-workload-claude | B | historical | False | True | open | 0 | None |
| 2026-12-12-trace-diagram-origami-muse | B | historical | False | True | open | 0 | None |
| 2026-12-12-unique-target-and-board-wire-codex | B | historical | False | True | open | 0 | None |
| 2026-12-12-wire-cost-shared-fold-codex | B | historical | False | True | open | 0 | None |
| 2026-12-13-f-bit-variants-and-monotonicity-catalogue-f-stored-derived-dropped-derived-state-operations-under-correction-claude | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-13-f1f2-encoding-and-lifecycle-pricing-codex | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-13-gen-spec-kernel-prototype-strict-legal-default-own-effect-fold-end-state-2-digests-in-rule-c-and-auto-accept-scope-ported-vectors-reliability-claude | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-13-in-act-authority-variants-a-boundary-b-member-c-both-verdicts-o-twins-cost-attacks-inventory-fix-claude | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-13-laws-first-generator-gen-2-positions-stems-continuations-and-the-phase-category-from-stated-laws-earn-its-bit-per-axis-claude | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-13-legal-terminal-sample-fix-axes-and-roles-minimality-deferred-o-s-f-consequences-with-in-rule-c-and-auto-accept-phase-pairings-one-by-one-canonical-end-state-candidate-and-refusal-to-clause-map-claude | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-13-wire-sequence-cost-codex | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-15-codex-113-f1-fixtures-against-the-gen-spec-kernel-prototype-legal-executions-illegal-probe-verdicts-centre-versus-annotation-digests-unmodelled-shapes-check-discipline-claude | A2 | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-16-board-lifecycle-authority-muse | A2 | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-16-lifecycle-validation-o-scope-codex | A2 | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-16-reader-semantic-topology-codex | A2 | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-17-aud-fuzz | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-17-category-algebra | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-17-gen-spec-2-kernel-v2 | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-17-kernel-v3-category | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-17-signature-census-pairs | A | publish | True | True | closed | 0 | gen-spec-2 |
| 2026-12-18-kernel-holes-fix | A | publish | True | True | closed | 0 | gen-spec-2 |

## Changed paths

- `design/schema.json` (design)
- `design/stream.json` (design)
- `design/stream/authority-and-packs.md` (design)
- `design/stream/entry-grammar.md` (design)
- `design/stream/integrity-and-replay.md` (design)
- `design/stream/kernel-identity.md` (design)
- `design/stream/loom.md` (design)
- `design/stream/one-log.md` (design)
- `design/stream/people-and-agents.md` (design)
- `design/stream/persistent-questions.md` (design)
- `design/stream/relations-and-matrix.md` (design)
- `design/stream/relativity-of-data.md` (design)
- `design/stream/starting-inquiry.md` (design)
- `design/stream/text-wire-header.md` (design)
- `design/stream/the-books.md` (design)
- `design/stream/unfolding-kernel.md` (design)
- `design/stream/verbs-and-phases.md` (design)
- `labs/2026-12-17-aud-fuzz/lab.json` (other)
- `labs/2026-12-17-category-algebra/lab.json` (other)
- `labs/2026-12-17-gen-spec-2-kernel-v2/lab.json` (other)
- `labs/2026-12-17-kernel-v3-category/lab.json` (other)
- `labs/2026-12-17-signature-census-pairs/lab.json` (other)
- `labs/2026-12-18-kernel-holes-fix/lab.json` (other)
- `labs/status.csv` (other)

## Stale terms


## Gate errors


## Checklist

- [ ] Owner version/state taps per section (batch)
- [ ] Edit upstream design prose, never site copies
- [ ] Start/catalog/Handbook sweep; stale lint clean or waived
- [ ] sync --check, sync, tests/build/preview, 9-tab live verify
- [ ] Record revision and waivers; attach this matrix to the PR
