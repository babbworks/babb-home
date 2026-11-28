# 08 · What the single letters are for now

*2026-11-23.*

## First question: what other single-letter op codes might be useful?

Once verbs carry *what* an act is, a letter earns one of the 26 slots only if it names a **family**. A family needs three things:
- a distinct claim that views want to select as a group;
- a replay behaviour its verbs share;
- context that the letter implies, so `ctx` doesn't have to repeat it.

**Strong candidates:**

| Letter | Family | Why |
| --- | --- | --- |
| **Q** | Queue / wait | Time spent waiting is invisible today. Lead time is waiting plus working, and waiting is where most elapsed time goes. |
| **C** | Commitment | Promises, orders and due dates: the output side owed to people. Lateness is the comparison against what actually happened. |
| **P** | Power | Mode changes, gating and supply events explain the energy readings. ZAKO is a power-oriented OS. |
| **I** | Identity / declaration | The home for declaring objects ([05](05-lineage-concepts-bundy-to-pacioli.md)), and for grants as replayable records |
| **X** | Exchange / hand-off | Delegations and approvals, where time and context get lost |
| **V** | Verification | Tests, inspections, review. Efficiency without quality is false. |
| **O** | Output | The numerator of efficiency |

**Weaker:** J (private journal), E (error and retry), K (clock sync).

**Two observations:**
- **The candidates rediscover ZAKO's own blocks.** Thinking about families independently leads back to ZAKO's grouping. That argues for one namespace, not two, and exposes a collision: ZAKO block letters would take R and S, which Workwarrior already uses.
- **Case could carry how a value is known.** Uppercase for observed, lowercase for derived (`M` measure, `m` estimate), at zero cost.

**Lineage names for the new views:**
- Erlang for queues;
- Gantt for plan against actual;
- Shewhart for quality;
- Watt for power;
- the Gilbreths' *therbligs*, about 18 elemental motions including *avoidable* and *unavoidable delay*. They are the nearest historical precedent to a universal vocabulary of the smallest acts.

## Second question: setting the candidates aside, what role do letters play now?

The letters stop being the record's type. They lose four jobs:
- saying what kind of act (now the verb);
- open, close or instant (now the phase);
- setting the domain (now per run);
- defining the payload (now the vocabulary).

**They keep three roles:**
1. **The compatibility spelling in the canonical line.** Every existing lens filters on the letter, and the vocabulary maps (letter, action) to a type.
2. **A profile:** which local rules apply. ATTEND means one thing for a punch clock and another for a meeting. ESTIMATE about a person's focus brings privacy and method rules.
3. **The lineage and view name.**

**What becomes of each letter:**

| Letter | Becomes |
| --- | --- |
| T | Profile for work items |
| B | Presence (ATTEND, paired by interval); the Bundy view |
| F | State changes against a declared state machine; Frick |
| D | Derived signal series, restricted; Dey |
| A | NOTE |
| H, S | Retire; their jobs pass to the log's own verbs |

**Recommendation: one meaning per letter.** Letters are Workwarrior profiles. The printable type should use something else (verb names or codes), not ZAKO block letters.

> Verbs make every act comparable; profiles keep the local rules that make each act correct.

## Third question: what is a profile?

**A single letter that adds local rules to a universal verb.** It's declared once in the Codebook and can carry:
- **pairing rules:** for example, B pairs by interval, never by object alone;
- **required details:** for example, D needs method and window;
- **privacy;**
- **a state machine;**
- **the view it feeds.**

In compact and binary forms, the letter appears only when it adds a rule the verb doesn't already imply.

## In the code

The Rust kernel's type token is `[P:]VERB[phase]`, with an optional profile letter.
