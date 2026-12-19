---
---
Some questions outlast any one proposed answer. This section collects the larger ones, those that cut across the other sections, together with the recommendations already on the table. It matters because this is where outside thought can change the direction, and because a recommendation recorded here is not the same as a decision.
{: .plain}

### Recommendations that have a default

The overview records each open decision with a recommended default, so an implementer can proceed. Several are visible in the 24 November Rust build.

| Question | Recommendation |
| --- | --- |
| Is phase its own part of the type? | Yes; paired verbs stay instant lifecycle claims |
| Do the letters become profiles? | Yes |
| How is a type spelled? | Verb names in the canonical line, phase marks in the run form |
| Names or numeric codes? | Names, with codes in binary |
| Which hash? | SHA-256, with a rule allowing replacement |
| One root at genesis or several? | Several, with a threshold |
| Consumption postings written or implied? | Implied |
| Late entries for a closed period? | An adjustment in the open period |
| Overlapping capacity? | Flag it; split only by a declared rule |
| Must views be pure? | Yes; anything else is an estimate |
| A declarative view language? | Yes, with code as the escape |
| Conflicting packs? | Refuse adoption |
| Is viewing a view recorded? | No by default |

A recommended default lets work proceed and does not close a question.
{: #defaults data-kind="logic" data-name="A default is not a decision" data-from="kernel-identity-core-rules"}

### Where design generations differ

These differences are findings of an active design. Each is a place to look harder.

| Subject | The difference |
| --- | --- |
| Seed contents | Whether containers, roles and meanings are preloaded or defined later |
| Final replay | Checking early history under completed rules is a separate act from authorizing it |
| Type encodings | A 64-verb byte, a 128-position coordinate and six stored bits belong to different generations |
| Evidence and phase | Whether how a thing is known is folded into the sample phase or kept apart |
| Containment | Tree ancestry, set inclusion, multiple membership and participation over time obey different laws |
| Pair classifications | Financial pairs, flow archetypes and engineering renderings need mapping by exact versions |
| Retirement and supersession | Whether retiring an occurrence and correcting a claim are equivalent |
| Universality | Neither a count of cells nor finite inference establishes coverage |

### Obligations not yet met

| Deliverable | What completion needs |
| --- | --- |
| Bootstrap grammar and transcript | Exact bytes, references, errors, limits; every record, check, activation and seal |
| Operator workbook | Effects, guards and invalid combinations for each supported position |
| Dependency accounting | Explicit dependencies and a comparison of trusted complexity |
| Books arithmetic in the seed | Exact aggregation, unit and boundary laws, overflow behaviour |
| Fact-role adequacy | Multiparty, evidence and bundle cases without loss of meaning |
| Cross-log contracts | Causality, completeness, conflict, reservation and federation |
| External effects | Idempotency boundaries, unresolved outcomes, recovery and compensation |
| Definition migration | Deprecation, dependent rules, preserved authority and replay |
| Predictive work | Models, assumptions, calibration and evaluation against outcomes |
| Conformance for the new seed | Independent readers and vectors |

A test would need to show that a claim holds, not only that an example works. Example success, formal proof and an authorized governance decision are different kinds of evidence.
{: #evidence-classes data-kind="logic" data-name="Three kinds of evidence" data-from="defaults"}

### Open questions

#### What stays fixed?
{: #what-stays-fixed data-state="open" data-from="kernel-identity-core-rules" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Every guarantee depends on something a reader must already have. A small fixed kernel is easy to audit and slow to change. A reader that learns its vocabulary changes easily and moves trust into activation and governance.

#### Does one vocabulary cover real work?
{: #does-one-vocabulary-cover-real-work data-state="open" data-from="verbs-and-phases-type-space" data-disposition="open" data-citation="regrade against 128/96+32, still empirical"}

The central bet is that people, machines and agents can be recorded in one grammar. The proposed tests are to map outside domains and to build an application purely as a view. Failure would show as domain dialects multiplying until no shared view can compare them.

#### Is the economy real for readers?
{: #is-the-economy-real-for-readers data-state="open" data-from="relativity-of-data-entry-cost" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Byte savings are shown in trial. Tokens, parse cost, human review and recovery from error are the costs that matter to people and agents, and cost per accepted outcome is the proposed measure.

#### What does a record establish about the world?
{: #what-does-a-record-establish-about-the-world data-state="open" data-from="people-and-agents-distinctions" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Acceptance shows that an entry met the rules, not that it is true. Which claims need witnesses, signatures or confirmation by another party, and how disagreement is kept visible, bear on everything built above the log.

#### Which bookkeeping entries can be continued?
{: #bookkeeping-continuations data-state="open" data-from="authority-and-packs-pack-identity,integrity-and-replay-chain" data-disposition="open" data-citation="regrade vs accounting kernel/books fold gen-spec-2"}

Section 6 of v0.1c <!-- retain-historical --> lets a root or the anchor grant's granter reverse a wrong time anchor with a move record (μ). It says nothing about the other bookkeeping entries (pack binds, peer pins, issuer declarations), or about ν or a `cites` link on any of them. Proposed default (Claude, 2026-12-09), as the two kernels now behave: only μ alone on a live time anchor is a continuation, and every other move or citation of a bookkeeping entry is refused (601). An issuer is already withdrawn by a declaration with value 0. A pack bind or peer pin would need its own reversal rule, because entries after it may depend on it. The owner's reading (2026-12-08) is that binds and pins act as seals against change, which can help exchanges between parties: once written they stand, and a correction is a later bind or pin. This is recorded as d-093 (open), and the refusal stays meanwhile. Marking the entries after a reversed anchor as **unsupported** is decided (d-092): the Reader does it when it builds a view, and the kernel keeps its verdicts.
