# 13 · A general theory of data relativity?

*2026-11-23.*

## The owner's claim

> I believe we have overall here something equivalent to a general theory of data relativity so to speak. We are reducing file sizes, file types and creating the conditions for countless types of applications to exist by our formats and rules.

## Where the analogy is exact

Relativity rests on two ideas:
- the laws are the same for every observer;
- what differs between observers is related by fixed transformations that preserve the invariants.

The system has the same structure:

| Relativity | The system |
| --- | --- |
| The invariant interval | The log: the same facts for every reader |
| Frames of reference | Contexts: the Codebook, Register, session and run |
| Transformations between frames | The three spellings, each decoding exactly to the others |
| No absolute simultaneity | No global "now"; ordering is a view, and only log position is absolute |
| Each observer's clock | Clock provenance per session |
| Conserved quantities | The Books |
| Frame-dependent measurements | Prices and views |

## The postulates

1. The record is invariant.
2. Encodings are equivalent.
3. Meaning is relative to the frame: `size(e) = H(e | frame)`.
4. Order is relative.
5. Conserved quantities are frame-independent; value is not.

**A sixth,** added when the owner asked whether registers and price tables could be logs too ([14](14-everything-is-an-entry.md)):

6. **The frame is recorded.** Declarations, prices and rules are entries, so the frame at any past moment can be rebuilt exactly.

## Why it enables countless applications

If every application is a view (a fold over the same log), building one means writing a function, not designing a new file format, database or integration. One record format replaces the task tracker's store, the timesheet, the meter export, the agent trace and much of the ledger file. **Reducing file *types* matters more than reducing file sizes.**

## The caution given

**Credit what is inherited.** The synthesis is the contribution, not the parts:
- double-entry bookkeeping;
- event sourcing;
- Shannon's information theory;
- Lamport's logical clocks;
- log-centred data systems.

**A theory earns the name by saying what would prove it wrong:**

| If this happened, the theory fails | Status at the time |
| --- | --- |
| An application can't be expressed as a fold over the log | Partly shown: balances, intervals, tasks, runs and gaps all rebuilt |
| Acts can't be expressed with the shared verbs without profiles multiplying out of control | Unproven |
| A spelling fails to decode exactly | Shown: every round trip was exact |
| Moving context upward doesn't reduce tokens or processing for real readers | Unproven: bytes fall; tokens are not yet measured |

> "Relativity of data" is a good name for the idea, and the postulates make it precise. Present it as invariants with stated tests, not a sweeping claim; the tests are what make it credible.

The one-page document is in [`../../overview/the-relativity-of-data.md`](../../overview/the-relativity-of-data.md).
