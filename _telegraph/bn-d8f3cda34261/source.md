# Bundy Lens: Technical Overview

**Status:** research synthesis; draft, unversioned, and not adopted as a STREAM method  
**Compatibility target under study:** STREAM v0.1b, round 14  
**Updated:** 2026-12-06

## Purpose

Bundy reconstructs time intervals from recorded boundary acts. It can answer questions such as which recorded activities were open at a chosen replay position, how long selected intervals lasted, how activity overlapped, and what evidence supports each result. It does not establish that unrecorded work did not happen, that an actor was continuously present, or that duration measures effort, quality, productivity, or wellbeing.

The family name identifies a class of views. A versioned method identifies the calculation. Historical Workwarrior shell and Operations methods differ in pairing, open-span treatment, attribution, and time coordinates. STREAM must specify the method it computes rather than inherit behavior merely because the name is Bundy.

This document is a technical map of the current inquiry. It records evidence and alternatives; it does not resolve the owner decisions in the lab worksheet or define a public method version.

## The operating path

A useful conceptual path is:

```text
source log(s)
  -> Reader: authenticate, replay, resolve declarations and expose evidence
  -> Bundy: choose eligible boundary evidence, pair, select, clip, measure
  -> result: values + basis + coverage + dispositions + provenance
  -> interface: render, filter, compare, or subscribe
```

This is a working contract, not a selected implementation architecture. Reader output should preserve what the log says and how replay interpreted it; Bundy supplies its own eligibility and calculation rules. A reader interface may expose the same core to a CLI, a headless process, a dashboard, or paced playback. Lenses may eventually need a supported way to read logs directly for different consumers. That deeper log-access service remains a STREAM project question.

Bundy is naturally useful for historical analysis and for showing recorded activity underway. An open begin can be shown as an open recorded interval at an explicit replay cutoff and evaluation time. That is not proof of present liveness. A heartbeat or other freshness signal needs separately defined evidence. A live dashboard can combine Bundy with other lenses, but the combined view must name each method and the evidence each contributes.

## Inputs and identity

A reproducible query needs to pin at least:

- STREAM specification identity and compatible revision or kernel fingerprint;
- log identity and a replay cutoff, ideally the exact prefix or per-log prefix vector;
- the Reader interpretation and its version or content identity;
- the time coordinate used for interval boundaries and the evaluation instant for open spans;
- a boundary selector and all Bundy eligibility rules;
- post-pair filters, report window, and method controls;
- visibility and source coverage known to the caller;
- the exact Bundy method identity and version once adopted.

The experiment currently pairs an end to the begin position named by the Reader-resolved `cites` target. Pairing exact identities handles duplicate begins without guessing: two begins are two open candidates, and an end closes only the cited begin. Pair first, then apply interval-level selection, unless a chosen method explicitly establishes another order. A fallback based on `(verb, object, actor)` would be a different method for records without explicit citations, not an implicit recovery rule.

In v0.1b, the kernel-derived actor is `for`, otherwise `rec`, and accepted recording is authority-checked. The current adapter additionally rejects actor or subject mismatches after pairing, but the spec's cites rule does not fully settle whether end slots must repeat the begin's subject and other fields. That is an unresolved boundary-eligibility question, not a safe assumption to bury in code.

The principal candidate selector is an `is` relation with the `activity` property. STREAM records can contain other phased relations (`in`, `to`, `may`) that describe different concepts. The eligible evidence part also remains open: the adapter currently includes reported (`F=1`) boundaries without distinguishing them and does not implement promotion through `records`. Reader acceptance, Bundy eligibility, user selection, and display are separate stages and should remain explainable as such.

## Time and replay

Duration is only meaningful if begin and end occurrence times are both available on a comparable coordinate. Round 14 separated authority time from entry time deltas. In the r3 Python Reader, the public `Item.time` remains the authority-anchor time rather than exposing each entry's reconstructed occurrence time. In the Bundy experiment, 10 of 25 assertions pass and 15 time-dependent assertions fail against this Reader interface. The underlying deltas are decoded, but the needed per-entry occurrence-time coordinate is not exposed to the adapter.

The Reader contract therefore needs to expose occurrence time separately from authority time, including a declared rule for refusals and failed batches that have positions but no accepted time delta. Anchor resets, overflow recovery, and comparability across journals also need explicit cases. This is a compatibility finding; it is not a reason to invent duration from authority time.

Three coordinates must not be conflated:

1. **Replay cutoff:** which accepted or refused positions are visible to the query.
2. **Report window:** which part of the reconstructed interval is measured.
3. **Evaluation instant:** the time at which an open span's age is calculated.

For a closed interval `[s,e)` and window `[a,b)`, a common candidate clipping rule is `[max(s,a), min(e,b))`, with length `max(0, min(e,b)-max(s,a))`. Whether a mere edge contact is returned as a zero-length row or only appears in coverage is still a decision. An open interval has no recorded end; a candidate age is `evaluation-s`, while whether and how it contributes to duration totals is not adopted. An evaluation earlier than the begin cannot produce a negative age and must be explicitly excluded or reported as unsupported.

A fixed prefix makes historical replay stable when later entries arrive. A moving evaluation instant can change open ages without changing the prefix. A newly accepted end changes the prefix and turns an open span into a closed one. A saved or cached result must distinguish these changes.

## Candidate outputs and measures

The experiment keeps four measures distinct:

- **Run time:** sum of clipped durations of selected runs. Overlap counts once for each run.
- **Actor time:** for each actor, union that actor's selected intervals, then sum those per-actor unions. Two simultaneous runs by one actor count once during their overlap; two actors can each contribute time during the same wall interval.
- **Wall coverage:** union of all selected clipped intervals, independent of actor count.
- **Peak concurrency:** maximum number of selected runs active at once under a half-open interval sweep. End points are processed before begins at the same instant. Whether a second peak by distinct actor is useful is open.

For two 60-second runs overlapping by 30 seconds, run time is 120 seconds and wall coverage is 90 seconds. If one actor performed both, actor time is 90 seconds; if two actors performed one each, actor time is 120 seconds. Peak run concurrency is 2 in both cases. These measures answer different questions and should not be collapsed into one label such as “time worked.”

The candidate result also reports closed intervals, open spans, exclusions, refusals, and a summary. The round-2 adapter established a useful invariant: every begin that passes its actor filter lands in exactly one of `intervals`, `open_spans`, or `excluded`. The result should carry a basis (log and prefix identity, last position, specification, Reader, method, time unit, evaluation, filters, and window) and source addresses for derived rows. This is an experiment output shape, not a settled schema.

A result can be exact over the replayed prefix and still incomplete with respect to unrecorded work, caller visibility, or unknown journals. “Exact” should qualify the calculation over named evidence, not imply comprehensive observation of reality.

## Filters, controls, and saved views

Common controls are likely to include log or source, replay cutoff, time window, actor, object/subject, and evidence scope. Bundy-specific controls may include open versus closed status, overlap threshold, interval kind, or attribution policy. A lens interface should keep three stages visible:

- **Eligibility controls** decide which evidence can participate before pairing, such as boundary kind, evidence part, and time basis.
- **Selection controls** narrow reconstructed intervals after pairing, such as actor, subject, window, and status.
- **Presentation controls** change ordering, grouping, or display without changing the underlying result.

This separation matters: filtering out one endpoint before pairing can manufacture an orphan; filtering complete intervals after pairing cannot. The exact stage for each shared filter belongs in a reusable lens design template. A saved view should pin method, specification and Reader identities, prefix/evaluation policy, selector, filters, window, visibility basis, and freshness policy. “Now” views need moving evaluation semantics; historical views can use immutable cutoffs.

Dashboards may keep a stable narrowed view open, while users temporarily adjust common filters or Bundy controls. A displayed live state should identify whether it is a fixed historical prefix, a moving view, stale, partially covered, or unsupported. Interfaces should not silently turn missing evidence into zero.

## Reader and direct log access

The Reader is an opportunity to serve multiple consumers without imposing one interface. A single replay core may support CLI/headless readers, a Reader Interface, simulation playback, dashboards, and batch analysis. Its contract should expose source locations, replay disposition, authority/acceptance interpretation, declarations in force, occurrence time, resolved citations, exact query basis, coverage, and supported incremental updates without rewriting the source meaning.

Bundy currently consumes Reader evidence. That path supports consistency and reusable replay work, but it also creates a dependency on a Reader API that is still nascent. Direct lens access to logs could serve specialized consumers, but would need to preserve verification, authorization, visibility, replay cutoff, and source provenance. Whether log access is provided as a Reader service, a shared substrate, or a constrained lens capability is open. The early Reader should be shaped by a cross-lens demand survey, not only by Bundy.

Other families already imply different Reader needs: Board needs open state and freshness; Frick and Baldwin need versions and deltas; Hollerith needs event-to-cell indexing; Dey and Felt need sampled time series and gaps; Sessions needs ordered grouping with gap thresholds; Pacioli needs book/unit balances; Erlang needs queue arrival and departure matching; Gantt needs plan versions; Shewhart needs declared baselines. This is evidence for a composable serving contract, not a conclusion that every feature belongs in one Reader process.

## Resource behavior and scale

The current Python experiment performs a full replay, scans records, builds start/end maps, constructs detailed result lists, sorts ranges for unions and creates concurrency change points. Its adapter-level path is roughly `O(N + K log K)` time and `O(N + K + O + R)` additional state, where `N` is source positions, `K` selected closed intervals, `O` open spans, and `R` refusal/exclusion details. Reader internals and serialization add costs.

Recorded local warm-run evidence used Python 3.12.3 and three repetitions. For the 15-position hand fixture it observed 0.0023 seconds and 77 KB Python traced peak; for 2,327 positions, 0.2086 seconds and 10.6 MB; for 9,108 positions, 0.8633 seconds and 41.4 MB. These are observations from one machine and synthetic inputs, not capacity estimates. `tracemalloc` excludes some process memory. The incremental experiment retained full Reader state and is not bounded-memory streaming.

A lens system should budget replay state, indexes, method-specific projections, result rows, response serialization, and concurrent queries separately. Candidate techniques have different tradeoffs:

- shared replay state can avoid repeating verification but increases retained memory and visibility complexity;
- indexes can reduce repeated scans but need update and invalidation rules;
- aggregate-only outputs reduce response materialization but do not eliminate replay or exact coverage scans;
- paged detail bounds a page, not the total scan or a complete export;
- incremental updates can help append-only tails but corrections, revocations, and out-of-order evidence may require invalidation or recomputation;
- caches need a key over every result-changing input, and explicit freshness, eviction, and privacy boundaries.

Before extrapolating to dozens or hundreds of machines, measure replay, projection, output, and cache separately. Include cold and warm I/O, RSS, concurrent readers, actor/open-span distribution, late evidence, visibility changes, and correctness comparison at pinned prefixes. Synthetic workload timing is illustrative and not fitted to observed human or agent work.

## Evidence and verification status

The Bundy lab contains a 15-position hand answer key, a mixed synthetic workload (9,108 positions), and a handoff workload (2,327 positions), plus a reader compatibility pack and source snapshots. The hand example distinguishes run, actor, and wall measures. Larger fixture counts are useful for structural coverage, but current round-14 checks do not provide independent duration oracles for every synthetic interval. The synthetic timing audit cautions against treating regular hand timings or selected duration menus as measured behavior.

The latest recorded compatibility check says the round-14 Python Reader passes 27/27 v0.1b conformance vectors and 46/46 unit tests. Bundy passes 10/25 assertions on that interface; the 15 failures depend on occurrence time. These counts describe the recorded lab run, not a release gate or owner decision. The method remains unversioned. The lab questions are mostly Exploring; proposed answers and tests do not adopt them.

## Unresolved decisions before a first method version

The owner-review worksheet and question register remain the decision record. High-impact items include:

1. Which relation, property, phase, evidence part, and records promotion define eligible boundaries?
2. What must match between cited begin and end: actor, subject, object, property, kind/value, recorder, or only specified slots?
3. What occurrence-time contract applies across anchors, refusals, batches, clock resets, overflow, and multiple journals?
4. What are the zero-length, open-span, edge-contact, clipping, and evaluation rules?
5. How are actor attribution, cross-actor closure, handoffs, actor unions, and concurrency defined?
6. Which output rows and denominators account for candidates, exclusions, refused positions, visibility limits, and unknown coverage?
7. Which filters are shared, which are Bundy controls, and at what stage does each apply?
8. What query basis and freshness information makes a saved or live result reproducible?
9. What invalidates cached results after append, correction, authority or visibility change, and method/spec update?
10. Which fixtures independently distinguish the chosen method from plausible alternatives, and what resource budgets are meaningful for target environments?

The efficient path is to choose one high-impact rule at a time, write its alternatives and consequences, add a small distinguishing fixture with an independent answer key, and rerun compatibility against the declared Reader. Then record the owner's choice, create a versioned method identity, and only afterward adapt implementations.

## Source map

All paths below are in the STREAM repository unless a repository is named.

- `spec/versions/v0.1b.md` and `spec/versions/README.md` — target specification and version record.
- `spec/lenses/README.md` and `spec/lenses/bundy/draft.md` — family inventory and current draft.
- `labs/2026-12-01-bundy-interval-reconstruction-codex/README.md` — lab overview and dated findings.
- `labs/2026-12-01-bundy-interval-reconstruction-codex/notes/question-register.md` — open and exploring questions.
- `notes/round14-reader-compatibility.md` — occurrence-time compatibility result.
- `notes/bundy-owner-review-worksheet.md` — decision alternatives for owner review.
- `notes/reader-lens-operating-model.md` and `notes/reader-demand-survey.md` — serving concepts and cross-lens Reader demands.
- `notes/bundy-boundary-evidence-pairing.md`, `notes/bundy-window-open-time-semantics.md`, and `notes/bundy-actor-attribution.md` — reconstruction details.
- `notes/bundy-result-status-and-freshness.md`, `notes/bundy-incremental-dependency-map.md`, and `notes/bundy-resource-cost-map.md` — output, updates, and costs.
- `notes/synthetic-timing-assumption-audit.md` — limits of synthetic timing evidence.
- `files/experiments/bundy-projection/` — code, fixtures, answer keys and recorded observations.

