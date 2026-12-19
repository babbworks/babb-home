# Spec-update coverage matrix · stream · b9dce8d → 30f5862

Current bundle: `gen-spec-2` · questions: 47 (audit said 48; extraction finds 47 #### questions) · gate: FAIL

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
| starting-inquiry | v0a | None | None | — | 3 | rewrite-to-current |
| one-log | v0a | None | None | — | 2 | rewrite-to-current |
| relativity-of-data | None | proposed | None | — | 3 | rewrite-to-current |
| kernel-identity | v0a | None | None | — | 2 | rewrite-to-current |
| entry-grammar | v0a | None | None | — | 4 | rewrite-to-current |
| verbs-and-phases | v0a | None | None | — | 3 | rewrite-to-current |
| authority-and-packs | v0a | None | None | — | 3 | rewrite-to-current |
| the-books | v0a | None | None | — | 2 | rewrite-to-current |
| integrity-and-replay | v0a | None | None | — | 3 | rewrite-to-current |
| text-wire-header | adopted | open | None | — | 3 | rewrite-to-current |
| people-and-agents | None | proposed | None | — | 3 | rewrite-to-current |
| unfolding-kernel | None | open | None | — | 4 | rewrite-to-current |
| relations-and-matrix | None | open | None | — | 4 | rewrite-to-current |
| loom | None | proposed | None | — | 3 | rewrite-to-current |
| persistent-questions | None | open | None | — | 5 | rewrite-to-current |

## Questions

| Section | Question | Disposition | Citation |
|---|---|---|---|
| starting-inquiry | Do shorter spellings cost fewer tokens? | MISSING |  |
| starting-inquiry | What does native parsing cost? | MISSING |  |
| starting-inquiry | Which source definition wins where specifications disagree? | MISSING |  |
| one-log | How is a view declared so that it can be checked? | MISSING |  |
| one-log | How does state beyond one log work? | MISSING |  |
| relativity-of-data | Do the shared verbs reach other domains? | MISSING |  |
| relativity-of-data | Does a larger frame pay off for readers? | MISSING |  |
| relativity-of-data | Which applications are not folds? | MISSING |  |
| kernel-identity | How does a running log move to a new kernel? | MISSING |  |
| kernel-identity | Is the page sufficient on its own? | MISSING |  |
| entry-grammar | Where do implementation limits belong? | MISSING |  |
| entry-grammar | Which characters are spaces? | MISSING |  |
| entry-grammar | How will other spellings be framed on the wire? | MISSING |  |
| entry-grammar | What replaces SHA-256? | MISSING |  |
| verbs-and-phases | Do 64 verbs cover enough domains? | MISSING |  |
| verbs-and-phases | Which further families deserve a letter? | MISSING |  |
| verbs-and-phases | Should case say how a value is known? | MISSING |  |
| authority-and-packs | Should acting as root need more than one root? | MISSING |  |
| authority-and-packs | How is a recorder authenticated? | MISSING |  |
| authority-and-packs | Should pack conflicts always refuse? | MISSING |  |
| the-books | One person on two machines at once | MISSING |  |
| the-books | Closing without replaying everything | MISSING |  |
| integrity-and-replay | Who witnesses the chain? | MISSING |  |
| integrity-and-replay | More than one writer | MISSING |  |
| integrity-and-replay | Verifying a long history cheaply | MISSING |  |
| text-wire-header | What happens when the time difference overflows? | MISSING |  |
| text-wire-header | How does a header announce its version? | MISSING |  |
| text-wire-header | Which control-character grid is right? | MISSING |  |
| people-and-agents | How is an approval tied to exactly what it approved? | MISSING |  |
| people-and-agents | How do independent organisations reconcile? | MISSING |  |
| people-and-agents | How can people contest a record about them? | MISSING |  |
| unfolding-kernel | Is recursion worth its engine? | MISSING |  |
| unfolding-kernel | When may absence support a conclusion? | MISSING |  |
| unfolding-kernel | What is the smallest bootstrap grammar? | MISSING |  |
| unfolding-kernel | Which mechanisms are fixed? | MISSING |  |
| relations-and-matrix | Can all 128 be inhabited? | MISSING |  |
| relations-and-matrix | Can the stored bits recover the context? | MISSING |  |
| relations-and-matrix | What happens across row boundaries? | MISSING |  |
| relations-and-matrix | How do Pairs' account relations map? | MISSING |  |
| loom | Where do rules run? | MISSING |  |
| loom | How much general programming? | MISSING |  |
| loom | Who may adopt an application? | MISSING |  |
| persistent-questions | What stays fixed? | MISSING |  |
| persistent-questions | Does one vocabulary cover real work? | MISSING |  |
| persistent-questions | Is the economy real for readers? | MISSING |  |
| persistent-questions | What does a record establish about the world? | MISSING |  |
| persistent-questions | Which bookkeeping entries can be continued? | MISSING |  |

## Changed paths

- `spec/versions/gen-spec-2.md` (spec)
- `design/gen-spec-2-reference-pack/FREEZE.md` (design)

## Stale terms

- _design/stream/starting-inquiry.md:24 64-verbs → rewrite: BitPads contributed framing that states context once. BitLedger contributed a compact accounting component and a balance check across a group. ZAKO contributed shared meanings: a Codebook of 64 verbs 
- _design/stream/entry-grammar.md:47 64-verbs → rewrite: The 64 verbs form eight blocks of eight: System, Identity, Structural, Exchange, Work, Observe, Schedule and Learning. ATTEND with phase begin is `0x76`; QUERY with phase end is `0xB8`; MEASURE with p
- _design/stream/verbs-and-phases.md:24 64-verbs → rewrite: Four phases over 64 verbs give 256 types, exactly one byte. The verb is itself structured as $$v = 8 \cdot \mathrm{block} + \mathrm{index}$$.
- _design/stream/verbs-and-phases.md:75 64-verbs → rewrite: #### Do 64 verbs cover enough domains?
- _design/stream/text-wire-header.md:65 v01 → retain-historical: ### The compact header, draft v0.1
- _design/stream/text-wire-header.md:68 version-1-kernel → retain-historical: A fixed-width header sits in front of a payload so a reader can decide from the header bits whether a line can match a query, and skip the payload unread. It is a working draft adopted on 27 November 
- _design/stream/text-wire-header.md:94 64-verbs → rewrite: The header's first field is a 7-bit position in a 128-position map, with modality, direction and role presence beside the phase. The version 1 kernel instead names one of 64 verbs with a phase. The he
- _design/stream/text-wire-header.md:94 version-1-kernel → retain-historical: The header's first field is a 7-bit position in a 128-position map, with modality, direction and role presence beside the phase. The version 1 kernel instead names one of 64 verbs with a phase. The he
- _design/stream/persistent-questions.md:87 v01 → retain-historical: Section 6 of v0.1c lets a root or the anchor grant's granter reverse a wrong time anchor with a move record (μ). It says nothing about the other bookkeeping entries (pack binds, peer pins, issuer decl
- standards/stream/index.html:82 64-verbs → rewrite: <div class="row"><span class="k"><a href="https://github.com/babbworks/stream/tree/HEAD/crates/stream-kernel">stream-kernel</a></span><span class="v">Entry grammar, canonical JSON, exact decimals, the
- _data/catalog.yml:171 v01 → retain-historical: status: Draft · v0.1.1
- _data/catalog.yml:181 v01 → retain-historical: status: Draft · v0.1
- _data/catalog.yml:214 v01 → retain-historical: status: Published · v0.1

## Gate errors

- section starting-inquiry not reviewed_against gen-spec-2 (is None)
- question starting-inquiry#do-shorter-spellings-cost-fewer-tokens lacks disposition open/answered/superseded
- question starting-inquiry#what-does-native-parsing-cost lacks disposition open/answered/superseded
- question starting-inquiry#which-source-definition-wins-where-specifications-disagree lacks disposition open/answered/superseded
- section one-log not reviewed_against gen-spec-2 (is None)
- question one-log#how-is-a-view-declared-so-that-it-can-be-checked lacks disposition open/answered/superseded
- question one-log#how-does-state-beyond-one-log-work lacks disposition open/answered/superseded
- section relativity-of-data not reviewed_against gen-spec-2 (is None)
- question relativity-of-data#do-the-shared-verbs-reach-other-domains lacks disposition open/answered/superseded
- question relativity-of-data#does-a-larger-frame-pay-off-for-readers lacks disposition open/answered/superseded
- question relativity-of-data#which-applications-are-not-folds lacks disposition open/answered/superseded
- section kernel-identity not reviewed_against gen-spec-2 (is None)
- question kernel-identity#how-does-a-running-log-move-to-a-new-kernel lacks disposition open/answered/superseded
- question kernel-identity#is-the-page-sufficient-on-its-own lacks disposition open/answered/superseded
- section entry-grammar not reviewed_against gen-spec-2 (is None)
- question entry-grammar#where-do-implementation-limits-belong lacks disposition open/answered/superseded
- question entry-grammar#which-characters-are-spaces lacks disposition open/answered/superseded
- question entry-grammar#how-will-other-spellings-be-framed-on-the-wire lacks disposition open/answered/superseded
- question entry-grammar#what-replaces-sha-256 lacks disposition open/answered/superseded
- section verbs-and-phases not reviewed_against gen-spec-2 (is None)
- question verbs-and-phases#do-64-verbs-cover-enough-domains lacks disposition open/answered/superseded
- question verbs-and-phases#which-further-families-deserve-a-letter lacks disposition open/answered/superseded
- question verbs-and-phases#should-case-say-how-a-value-is-known lacks disposition open/answered/superseded
- section authority-and-packs not reviewed_against gen-spec-2 (is None)
- question authority-and-packs#should-acting-as-root-need-more-than-one-root lacks disposition open/answered/superseded
- question authority-and-packs#how-is-a-recorder-authenticated lacks disposition open/answered/superseded
- question authority-and-packs#should-pack-conflicts-always-refuse lacks disposition open/answered/superseded
- section the-books not reviewed_against gen-spec-2 (is None)
- question the-books#one-person-on-two-machines-at-once lacks disposition open/answered/superseded
- question the-books#closing-without-replaying-everything lacks disposition open/answered/superseded
- section integrity-and-replay not reviewed_against gen-spec-2 (is None)
- question integrity-and-replay#who-witnesses-the-chain lacks disposition open/answered/superseded
- question integrity-and-replay#more-than-one-writer lacks disposition open/answered/superseded
- question integrity-and-replay#verifying-a-long-history-cheaply lacks disposition open/answered/superseded
- section text-wire-header not reviewed_against gen-spec-2 (is None)
- question text-wire-header#what-happens-when-the-time-difference-overflows lacks disposition open/answered/superseded
- question text-wire-header#how-does-a-header-announce-its-version lacks disposition open/answered/superseded
- question text-wire-header#which-control-character-grid-is-right lacks disposition open/answered/superseded
- section people-and-agents not reviewed_against gen-spec-2 (is None)
- question people-and-agents#how-is-an-approval-tied-to-exactly-what-it-approved lacks disposition open/answered/superseded
- question people-and-agents#how-do-independent-organisations-reconcile lacks disposition open/answered/superseded
- question people-and-agents#how-can-people-contest-a-record-about-them lacks disposition open/answered/superseded
- section unfolding-kernel not reviewed_against gen-spec-2 (is None)
- question unfolding-kernel#is-recursion-worth-its-engine lacks disposition open/answered/superseded
- question unfolding-kernel#when-may-absence-support-a-conclusion lacks disposition open/answered/superseded
- question unfolding-kernel#what-is-the-smallest-bootstrap-grammar lacks disposition open/answered/superseded
- question unfolding-kernel#which-mechanisms-are-fixed lacks disposition open/answered/superseded
- section relations-and-matrix not reviewed_against gen-spec-2 (is None)
- question relations-and-matrix#can-all-128-be-inhabited lacks disposition open/answered/superseded
- question relations-and-matrix#can-the-stored-bits-recover-the-context lacks disposition open/answered/superseded
- question relations-and-matrix#what-happens-across-row-boundaries lacks disposition open/answered/superseded
- question relations-and-matrix#how-do-pairs-account-relations-map lacks disposition open/answered/superseded
- section loom not reviewed_against gen-spec-2 (is None)
- question loom#where-do-rules-run lacks disposition open/answered/superseded
- question loom#how-much-general-programming lacks disposition open/answered/superseded
- question loom#who-may-adopt-an-application lacks disposition open/answered/superseded
- section persistent-questions not reviewed_against gen-spec-2 (is None)
- question persistent-questions#what-stays-fixed lacks disposition open/answered/superseded
- question persistent-questions#does-one-vocabulary-cover-real-work lacks disposition open/answered/superseded
- question persistent-questions#is-the-economy-real-for-readers lacks disposition open/answered/superseded
- question persistent-questions#what-does-a-record-establish-about-the-world lacks disposition open/answered/superseded
- question persistent-questions#bookkeeping-continuations lacks disposition open/answered/superseded
- unmapped critical changed document spec/versions/gen-spec-2.md
- stale term 64-verbs at _design/stream/starting-inquiry.md:24 disposition rewrite
- stale term 64-verbs at _design/stream/entry-grammar.md:47 disposition rewrite
- stale term 64-verbs at _design/stream/verbs-and-phases.md:24 disposition rewrite
- stale term 64-verbs at _design/stream/verbs-and-phases.md:75 disposition rewrite
- stale term v01 at _design/stream/text-wire-header.md:65 disposition retain-historical
- stale term version-1-kernel at _design/stream/text-wire-header.md:68 disposition retain-historical
- stale term 64-verbs at _design/stream/text-wire-header.md:94 disposition rewrite
- stale term version-1-kernel at _design/stream/text-wire-header.md:94 disposition retain-historical
- stale term v01 at _design/stream/persistent-questions.md:87 disposition retain-historical
- stale term 64-verbs at standards/stream/index.html:82 disposition rewrite
- stale term v01 at _data/catalog.yml:171 disposition retain-historical
- stale term v01 at _data/catalog.yml:181 disposition retain-historical
- stale term v01 at _data/catalog.yml:214 disposition retain-historical

## Checklist

- [ ] Owner version/state taps per section (batch)
- [ ] Edit upstream design prose, never site copies
- [ ] Start/catalog/Handbook sweep; stale lint clean or waived
- [ ] sync --check, sync, tests/build/preview, 9-tab live verify
- [ ] Record revision and waivers; attach this matrix to the PR

## Draft question dispositions (owner taps required)

| Section | Question | Draft disposition | Note |
|---|---|---|---|
| starting-inquiry | Do shorter spellings cost fewer tokens? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| starting-inquiry | What does native parsing cost? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| starting-inquiry | Which source definition wins where specifications disagree? | answered | gen-spec-2 adopted/frozen f43a4b4 is current; cite spec |
| one-log | How is a view declared so that it can be checked? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| one-log | How does state beyond one log work? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| relativity-of-data | Do the shared verbs reach other domains? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| relativity-of-data | Does a larger frame pay off for readers? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| relativity-of-data | Which applications are not folds? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| kernel-identity | How does a running log move to a new kernel? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| kernel-identity | Is the page sufficient on its own? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| entry-grammar | Where do implementation limits belong? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| entry-grammar | Which characters are spaces? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| entry-grammar | How will other spellings be framed on the wire? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| entry-grammar | What replaces SHA-256? | open-genuinely | typed sha256: digest adopted Card 1; migration still open |
| verbs-and-phases | Do 64 verbs cover enough domains? | superseded | 128 positions 96+32 gen-spec-2; rewrite question to 128 coverage |
| verbs-and-phases | Which further families deserve a letter? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| verbs-and-phases | Should case say how a value is known? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| authority-and-packs | Should acting as root need more than one root? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| authority-and-packs | How is a recorder authenticated? | open-genuinely | Bonjour signed session prototype; provider ingress unqualified |
| authority-and-packs | Should pack conflicts always refuse? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| the-books | One person on two machines at once | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| the-books | Closing without replaying everything | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| integrity-and-replay | Who witnesses the chain? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| integrity-and-replay | More than one writer | open-genuinely | one-writer-per-board standing; multi-writer unproved |
| integrity-and-replay | Verifying a long history cheaply | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| text-wire-header | What happens when the time difference overflows? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| text-wire-header | How does a header announce its version? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| text-wire-header | Which control-character grid is right? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| people-and-agents | How is an approval tied to exactly what it approved? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| people-and-agents | How do independent organisations reconcile? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| people-and-agents | How can people contest a record about them? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| unfolding-kernel | Is recursion worth its engine? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| unfolding-kernel | When may absence support a conclusion? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| unfolding-kernel | What is the smallest bootstrap grammar? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| unfolding-kernel | Which mechanisms are fixed? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| relations-and-matrix | Can all 128 be inhabited? | open-genuinely | 96 initiable + 32 secondary; inhabitation evidence partial |
| relations-and-matrix | Can the stored bits recover the context? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| relations-and-matrix | What happens across row boundaries? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| relations-and-matrix | How do Pairs' account relations map? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| loom | Where do rules run? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| loom | How much general programming? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| loom | Who may adopt an application? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| persistent-questions | What stays fixed? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| persistent-questions | Does one vocabulary cover real work? | open-genuinely | regrade against 128/96+32, still empirical |
| persistent-questions | Is the economy real for readers? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| persistent-questions | What does a record establish about the world? | open-genuinely | draft: regrade against gen-spec-2, owner tap |
| persistent-questions | Which bookkeeping entries can be continued? | open-genuinely | regrade vs accounting kernel/books fold gen-spec-2 |
