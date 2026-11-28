# The Relativity of Data

*Exported from the shareable document of the same name, 2026-11-24. Written 2026-11-23. A sixth postulate, "the frame is recorded", was agreed afterwards and appears in the [STREAM overview](stream-overview.md) and in [the analysis](../creation/analysis/13-relativity-of-data.md).*

Every observer reads the same record of what happened. What differs is the frame they read it in, and the frames are related by rules that preserve what matters. Five postulates make that precise, and four tests could prove it wrong.

## Postulates

1. **The record is invariant.** Every observer reads the same Log of acts. Only their Views differ.
2. **Encodings are equivalent.** Any spelling that decodes to the same entries is the same record: a readable line, a compact run, or binary.
3. **Meaning is relative to the frame.** An entry's meaning, and its size, depend on the context it is read in: the Codebook, the Register, the session, the run. The more the frame says, the less the entry must say.
4. **Order is relative.** There is no single "now" across recorders: occurrence time, arrival order and each clock differ. Time order is a View. Only an entry's position in a Log is absolute.
5. **Conserved quantities are invariant; value is not.** Energy, compute, material, tokens and money balance in every frame. Prices, costs and efficiency depend on the rules a View applies.

In two formulas:

```latex
S(T) = \sum_{t_i \le T} e_i
```

```latex
\operatorname{size}(e) = H(e \mid \text{frame})
```

Any state is the sum of the entries up to the moment asked about. An entry costs only the information its frame does not already supply.

## The analogy

Relativity says the laws are the same for every observer. What differs between observers is related by fixed transformations that preserve the invariants. The system has the same structure:

| In relativity | In the system |
| --- | --- |
| The invariant interval | The Log: the same facts for every reader |
| Frames of reference | Contexts: the Codebook, Register, session and run an entry is read within |
| Transformations between frames | The three spellings, each decoding exactly to the others |
| No absolute simultaneity | No global now: occurrence, arrival and clocks differ |
| Each observer's own clock | Clock provenance, declared per session |
| Conserved quantities | The Books: quantities balance in every frame |
| Frame-dependent measurements | Views: price, cost and efficiency depend on the rules applied |

## What follows

If every application is a View over one Log, then a new application is a new function, not a new file format, database or integration. A task board, a timesheet, a meter export, an agent trace and a ledger become readings of one history instead of five stores to reconcile. The reduction in file types matters more than the reduction in file sizes. Size still falls, though: a meter reading goes from about 110 bytes to 4 once its frame carries the rest.

## Lineage

Each part is inherited.

- **Double-entry bookkeeping:** quantities balance.
- **Event sourcing:** state is derived from a log of events.
- **Shannon's information theory:** an entry's cost given its context.
- **Lamport's logical clocks:** there is no global now.
- **Log-centred data systems:** the log as the shared source of record.

What is new is the synthesis:

- one shared vocabulary of acts across people, machines and agents;
- physical resources conserved alongside money;
- context layered so each entry carries only what is new;
- a declared recording depth, with the remainder stated;
- several encodings, each verified to decode exactly to the others.

## Tests

The idea earns the name *theory* only if it says what would prove it wrong. Two of these tests have trial evidence. Two are unproven.

| If this happened, the theory would fail | Postulate | Status |
| --- | --- | --- |
| A spelling fails to decode exactly to the record | 2 | Shown in trial: every run and binary form decoded byte for byte, across mixed, cascade and meter data |
| A useful application cannot be expressed as a fold over the Log | 1 | Partly shown: balances, intervals, task state, run trees, gaps and repricing all rebuilt from the Log alone |
| Acts cannot be expressed with the shared verbs unless profiles multiply without limit | 1, 3 | Unproven: the mapping is drafted, not yet tried across many domains |
| Moving context upward does not reduce tokens or processing for real readers | 3 | Unproven: bytes fall 45–96% in trial; tokens and native parse cost are not yet measured |

**Next steps:** measure token counts for each spelling, map two outside domains (a farm, an invoice cycle) onto the verbs, and build one application purely as a View.
