# 06 · The remaining names, and the cost of balances

*2026-11-23.*

## The question

Apply the same reasoning as [05](05-lineage-concepts-bundy-to-pacioli.md) to the rest of the inventor lineage: Burroughs, Baldwin, Grant, Felt and Cooper (from Workwarrior's original ten), and Babbage and Lovelace (from the Babbage–Lovelace framework note). Then answer the open decision questions, keeping in mind that **restating balances costs bytes**.

## Each concept against the test

| Concept | What it is | Effect on record creation |
| --- | --- | --- |
| **Burroughs:** accumulation | The adding machine printed every entry as it added, so the total came with its proof. Its governor made the result the same however hard the handle was pulled. | None new. The tape is provenance; the governor is retry identity. Both are already obligations. |
| **Baldwin:** deltas and reversibility | A modification carries new values. Checking or undoing it needs to know what it was applied to. | **A mutation of a shared object carries the version it was based on.** This replaces Frick's "from" state, since state can be derived from the version, and it exposes concurrent writers. Costs 1–2 bytes. |
| **Grant:** derived metrics | Aggregates and second differences | None. A *published* metric enters the log only as an attributed act. |
| **Felt:** density | Event counts depend on recording depth | None. Redefine density as **rates of conserved quantities**: power, utilisation, tokens per second. Event counts are secondary, labelled with depth. |
| **Cooper:** radial field | Time of day as angle, intensity as radius | None beyond the session timezone. The angle must use local time. |
| **Babbage:** the Engine | Store, mill and cards: lens architecture | None |
| **Babbage:** the Difference Engine | A smooth series is cheapest as a start value plus differences | An encoding choice only |
| **Babbage:** *On the Economy of Machinery and Manufactures* (1832) | Divide work by the skill each part needs, and pay for each part only at that level. This is the allotment question itself: did this step need the large model? | **New obligation: by what class of resource.** It is declared per actor, and recorded per act only when the class that served the act differed from the declared one. |
| **Lovelace:** "no pretensions whatever to originate anything" | A view never writes facts | **A view's result enters the log only as an attributed act** (an estimate or commit), with method, version and basis. |
| **Lovelace:** symbols with defined relations | Universal verbs need universal replay rules | **Every verb declares its replay behaviour** from a closed set. |
| **Lovelace:** successive approximation | Estimates get refined | **Supersession applies to every claim,** not only postings. |

## The balance question

The owner noted that balances can be byte-costly, because they get restated over and over. The rules adopted:

1. **Records carry movements, never balances.** Running balances, remainders and rates are computed.
2. **A Close commits to balances without restating them.** It carries a hash of the full balance table, plus period and count, so it has a fixed size whatever the number of accounts. Readers replay and check. A hash tree is optional, to prove one account's balance alone.
3. **Snapshots are caches, not records.** They're keyed to a log address, checked against the Close hash, and disposable.
4. **A total is written only when it is independent evidence,** such as a host meter. Otherwise the view adds up the children.
5. **Exception: cumulative counters.** The canonical record keeps the counter reading, so a lost sample loses nothing. The compact form stores only the change.

So the log holds **one balance-related record per period, of fixed size.**

## Decisions answered

| Decision | Answer |
| --- | --- |
| Declare objects once | **Yes.** Canonical lines keep the full ID; short references appear only in compact forms. Renaming is one modification. Undeclared objects are accepted and flagged. |
| "From" state on transitions | **Superseded** by the base version |
| Clock provenance and timezone | **Required per session.** It says the source (synced device, free-running device, GPS, server receipt or person), precision, sync offset, and an IANA zone. "Unknown" is allowed and flagged. |
| Retire the count-based Pacioli lens | **Yes.** Pacioli becomes the balance view. |
| Base version | **Yes,** for shared objects. Concurrent changes on one base are reported, not rejected. |
| Class of resource | **Yes, by exception** |
| Replay behaviour per verb | **Required,** from a closed set: instant observation, interval boundary, state transition, quantity movement, supersession, period close, declaration, annotation. That is 3 bits in the vocabulary. |
| Supersession for every claim | **Yes, within the same behaviour.** Only the latest version can be corrected. A superseded measurement keeps its original reading. |
| Felt as rates | **Yes, primary.** Event counts are secondary. |

## The obligations, updated

| A record must say… | From |
| --- | --- |
| when, by whose clock | Bundy |
| which act, its layout and its replay behaviour | Hollerith, ZAKO, Lovelace |
| on what: a declared object | Hollerith |
| based on which version | Frick, Baldwin |
| how much, from where, balanced | Pacioli |
| how it is known | Dey, Bundy |
| by what class of resource | Babbage |
| if derived: who, how, from what | Lovelace |

## Recorded as

STREAM Notation draft N13 and N14, and lineage entries BUR-*, BAL-*, GRA-1, FEL-1, COO-1, BAB-* and LOV-*.
