# 05 · Do the named concepts change how records are made?

*2026-11-23.*

## The question

Workwarrior's views were named for inventors: Bundy, Dey, Frick, Hollerith, Pacioli. They are mostly lenses over records. Is any of these concepts critical enough to change the standard way records are created?

## The test

A concept is only a lens if the lens can always give a correct answer from records made without it. If the concept needs information that exists only at the moment of the act, and is lost unless captured then, it has to change how records are created.

All five pass that test, each in one specific place, so **each contributes one obligation.**

## Hollerith: declare the card before punching it

**What his system relied on.** The card layout and the category codes were fixed before any card was punched. That is why tabulating worked.

**What breaks today.**
- **Objects are free strings,** and their attributes (`name`, `proj`, `tags`) are repeated in `ctx` on every line, though they describe the object, not the act.
- **The Hollerith grid gets bad columns:** `lathe-01` and `Lathe01` become two, and a renamed project splits its history.

**Change.** An object is introduced once by a declaration (CREATE or BIND) with its kind and attributes. Acts carry only its ID. The type-defined positional payload is the other half of the card design.

**Cost per record:** negative; it saves bytes.

**Not adopted:** "sorted by column 1" as a storage rule. It conflicts with append order being the address, so time order stays a view.

## Bundy: the clock, not the worker, supplies the time

**Interval identity.** An interval gets its identity when it begins, so overlapping intervals pair correctly. The begin/end phase comes from Bundy.

**Trusted time.** The worker supplies the act and the clock supplies the timestamp. Records today don't say where their time came from: an offline phone, a server receipt and a person typing "I left at 5" all produce the same integer.

**Change.**
- Each session declares its clock source, precision, last sync offset and timezone. Cooper and Bundy need local time of day.
- A time supplied by a person is marked as a claim.

**Cost per record:** zero, because it's stated per session.

## Frick: a transition names the state it leaves

**What breaks today.** A record that says only where an object went can't reveal a missed transition, or two agents both doing `start` on the same task. Producer sequence gaps catch losses per recorder, but nothing catches them per object.

**Change.** The vocabulary defines each object kind's state machine. A transition on a shared object carries the state it leaves. A mismatch is accepted and reported.

**Superseded in [06](06-lineage-concepts-burroughs-to-lovelace.md)** by a base version, which covers every kind of mutation.

## Pacioli: every quantity moves from somewhere

**What the lens does today.** It counts events and labels them credit or debit, so a start then a stop gives a "balance" of 2.

**Pacioli's real contribution.** No quantity is a bare number. It is a signed movement between accounts, and it balances.

**Already in the draft:**
- postings balance per unit;
- `use` vectors;
- remainders are stated.

**Refinements:**
- A `use` vector draws from a **pool** declared in the run header, so consumption is double-entry at zero cost per record.
- A **period close** is a record. (Its form was refined in [06](06-lineage-concepts-burroughs-to-lovelace.md): it commits by hash.)

**Retire** the count-based lens. It becomes a balance view.

## Dey: say how a value is known

**What breaks today.**
- **D samples aren't reproducible.** They are derived indices computed in the browser from 11 weighted signals with exponential smoothing, and the method isn't recorded.
- **The fallback isn't labelled.** With no samples, the lens builds lookalike values from event density without saying so.

**Change.**
- **A sample phase:** a declared series with a cadence, with gaps marked.
- **Derived values are estimates,** with method, version and window.
- **Views label their approximations.**
- **Signals about a person are restricted** by verb or domain, as ZAKO's JOURNAL is.

**Cost per record:** zero.

## The obligations of a record

| A record must say… | From | Usually stated |
| --- | --- | --- |
| when, by whose clock | Bundy | session |
| which act and its layout | Hollerith, ZAKO | codebook and vocabulary |
| on what: a declared object | Hollerith | once per object |
| from what state (later: based on which version) | Frick | per record, shared objects only |
| how much, from where, balanced | Pacioli | values per record; pool per run |
| how it is known | Dey, Bundy | type and run |

Five of the six cost nothing per record. **The inventor concepts mostly add obligations at the upper layers, not bytes at the record layer.**

## Recorded as

STREAM Notation draft N12, and lineage entries HOL-*, BUN-*, FRI-*, PAC-* and DEY-*.
