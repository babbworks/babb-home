---
---
Many people and machines read the same record of work, and they do not all read it the same way. This section states what is meant to stay identical for every reader, what is allowed to differ, and the arithmetic that connects the two. It matters because everything else in Stream is supposed to follow from these few statements, and because they are written so that they can be shown wrong.
{: .plain}

### The claim, and its status

The design conversation borrowed a name from physics: the *relativity of data*. The structural parallel is that every reader sees one invariant record, readers differ by their frames, and what differs between frames is connected by fixed transformations that preserve certain quantities. The sources ask for this to be presented as invariants with stated tests, not as a sweeping claim. The postulates are definitions and commitments. They are not derived from anything more basic, and two of the tests below have no evidence yet.

### Six postulates

1. **The record is invariant.** Every reader sees the same log. Readers differ only in the views they apply.
2. **Encodings are equivalent.** Any spelling that decodes to the same canonical entries is the same record.
3. **Meaning is relative to the frame.** An entry is read within a frame: the Codebook, the Register, the session and the run. The more the frame says, the less the entry needs to carry.
4. **Order is relative.** There is no global now. Occurrence time, arrival order and each recorder's clock can all differ. Time order is a view. Only an entry's position in the log is absolute.
5. **Conserved quantities are invariant; value is not.** Energy, CPU time, tokens, material and money balance in every frame. Prices and efficiency are views.
6. **The frame is recorded.** Declarations, prices, grants and the Codebook are entries themselves, so the frame any past entry was written in can be rebuilt exactly.
{: #postulates data-kind="logic" data-name="Six postulates"}

The sixth was added when the question arose whether registers and price tables could be logs as well.

### The log and the fold

A log $$L = e_1 \Vert e_2 \Vert \cdots \Vert e_n$$ is a sequence of entries, where $$\Vert$$ is concatenation. It grows only by appending an entry that is valid under the Codebook and the Register:

$$
L_{n+1} = L_n \Vert e \quad \text{if } \mathrm{valid}(e \mid \text{Codebook}, \text{Register})
$$
{: #append-rule data-kind="math" data-name="The append rule" data-from="postulates"}

Any state a reader cares about is a function of that log under versioned rules $$\theta$$, starting from an empty state $$S_0$$:

$$
S = f_\theta(L) = \mathrm{fold}(\mathrm{step}_\theta,\ S_0,\ L)
$$
{: #fold data-kind="math" data-name="State as a fold" data-from="append-rule"}

The two right-hand forms must always agree. The first is the definition. The second is how an implementation computes it: one step per entry, resumable from any verified checkpoint. A *view* is such a function. A task board, a timesheet, a meter export, an agent trace and a ledger are intended to be different choices of $$\mathrm{step}_\theta$$ over one history.
{: #view data-kind="definition" data-name="View" data-from="fold"}

Indexed by time, the sources write the same idea as

$$
S(T) = \sum_{t_i \le T} e_i \qquad \frac{dS}{dT} = \varepsilon(T)
$$
{: #state-in-time data-kind="math" data-name="State indexed by time" data-from="fold"}

where $$\varepsilon(T)$$ is the flow of acts at time $$T$$. "Sum" here means any combination performed one entry at a time: quantities add into balances, tasks accumulate into a board, spans nest into a run tree, and seals chain into a fingerprint. It is numeric addition only in the first of those cases. Power, utilisation and throughput are rates of the same flow.

### What an entry costs

Postulate 3 is stated quantitatively as

$$
\mathrm{size}(e) \approx H(e \mid \text{Codebook}, \text{Register}, \text{session}, \text{run})
$$
{: #entry-cost data-kind="math" data-name="The cost of an entry" data-from="postulates"}

where $$H$$ is conditional entropy in Shannon's sense: an entry should cost only the information its frame does not already supply. The sources do not specify a probability model over entries, so read the formula as the target the encodings aim at, not as a quantity that has been computed.

The frame is layered, and each fact is stated once, at the widest scope where it holds:

| Layer | Holds | Stated |
| --- | --- | --- |
| Codebook | Verbs, phases, units, payload layouts, replay behaviour | Once for every system |
| Register | Objects, actors, accounts, pools, clocks | Once per thing |
| Session | Recorder, clock source, timezone | Once per session |
| Run | Shared actor, object, unit, cadence | Once per run |
| Entry | Time, type, object, amounts | Every entry |
| Notes | Anything not yet foreseen | Only when needed, then promoted |

In the reference trial, a meter reading costs about 110 bytes in canonical form, 4 in run form, and under 1 in packed binary over a thousand readings. The run form in the 24 November Rust build is much less developed: it reaches about 3.2 times smaller than canonical, against about 28 times in the trial, and packed binary is not yet built.

### Conservation
{: data-version="v0a"}

Postulate 5 is where the record becomes accounting. Each posting's legs sum to zero for every unit $$u$$ and book $$b$$:

$$
\sum_{\text{legs}} q(u, b) = 0
$$
{: #legs-sum data-kind="math" data-name="Postings sum to zero" data-from="postulates"}

The balance of account $$a$$ in unit $$u$$ at time $$T$$ sums every movement up to $$T$$ over entries that have not been superseded, and a Close commits to the whole balance table by its hash:

$$
B(a, u, T) = \sum_{t_e \le T} q_e(a, u) \qquad C_T = \mathrm{hash}(B_T)
$$
{: #balance-and-close data-kind="math" data-name="Balance and Close" data-from="legs-sum,state-in-time"}

Resource use nests. A parent's use is its children's plus a remainder that must not be negative. With $$X$$ the CPU time and $$T$$ here the wall time of a span, utilisation $$\rho$$ and parallelism $$\pi$$ follow:

$$
U_{\text{parent}} = \sum U_{\text{children}} + R, \quad R \ge 0
$$
{: #remainder data-kind="math" data-name="Use nests with a remainder" data-from="legs-sum"}

$$
\rho = \frac{X_{\text{parent}}}{T_{\text{parent}}} \qquad \pi = \frac{\sum T_{\text{children}}}{T_{\text{parent}}}
$$
{: #utilisation data-kind="math" data-name="Utilisation and parallelism" data-from="remainder"}

Quantities in different units are never added. Comparing them needs a price table, which belongs to a view and is not a conversion within the record.

The 24 November Rust build implements balances from explicit legs and implied use, Close by hash, span pairing and attribution with remainders. It verifies a Close by recomputing from the start of the log, not from a checkpoint.

### Later entries revise earlier ones
{: data-version="v0a"}

Nothing written is changed. A later entry may refer to an earlier one, and the fold takes that reference into account, so a reading changes while the record does not. An AMEND names its target by address and gives a reason. In the 24 November Rust build, an AMEND that carries legs replaces its target's postings, and one without legs reverses them. An entry already superseded cannot be amended again; the latest version is amended instead. OPEN, COMMIT and ACK entries cannot be amended.

A fold can therefore be bounded by a position. Writing $$L_{\le p}$$ for the entries up to address $$p$$, the 24 November Rust build computes balances as

$$
B_p(a, u) = \sum_{e \in L_{\le p},\ e\ \text{not superseded within}\ L_{\le p}} q_e(a, u)
$$
{: #balance-at-position data-kind="math" data-name="Balance bounded by position" data-from="balance-and-close,append-rule"}

An entry counts as superseded only if the entry superseding it also lies within the bound. One of the implementation's tests posts a transformation yielding 92 kg of product, closes the period, then amends the yield to 91 kg. Folding the whole log gives 91. Folding to the earlier position gives 92, and the Close still verifies, because the amendment came after it. Both are correct readings of one record, taken at different positions.

### Order and trust
{: data-version="v0a"}

Only position is absolute. Integrity therefore attaches to position: each segment is sealed, and each seal chains onto the one before.

$$
s_k = \mathrm{hash}(s_{k-1} \Vert \mathrm{hash}(\text{segment}_k))
$$
{: #seal-chain data-kind="math" data-name="The seal chain" data-from="append-rule"}

Two submissions are the same retry when their recorder and producer sequence number match, and a recorder's gaps are the sequence numbers the log never received:

$$
\mathrm{retry}(e_1, e_2) \iff \mathrm{rec}_1 = \mathrm{rec}_2 \wedge \mathrm{ps}_1 = \mathrm{ps}_2
$$
{: #retry data-kind="math" data-name="When two submissions are one retry" data-from="append-rule"}

$$
\mathrm{gaps}(r) = \{1, \ldots, \max \mathrm{ps}_r\} \setminus \{\mathrm{ps}_e : e \text{ from } r\}
$$
{: #gaps data-kind="math" data-name="A recorder's gaps" data-from="retry"}

### The formula is the contract

Defining a balance as a sum over the whole log does not require computing it that way. Whatever is computed must match a full replay:

- running totals update only the accounts an entry touches;
- checkpoints give $$B_{\text{now}} = B_{\text{close}} + \sum (\text{entries since the close})$$, so replay covers only the open period;
- a cache can be checked against the Close and rebuilt if it fails;
- totals can be computed per account, segment or period in parallel;
- a correction applies the old value negated plus the new value.

The costs that remain are real. A full rebuild is linear in the size of the log and is needed after a rule change, an audit or a suspect cache. Medians and distinct counts do not merge across periods and need summaries designed for them.

### Where the analogy holds

| In relativity | In Stream |
| --- | --- |
| The invariant interval | The log: the same facts for every reader |
| Frames of reference | The Codebook, Register, session and run an entry is read within |
| Transformations between frames | The three spellings, each decoding exactly to the others |
| No absolute simultaneity | No global now: occurrence, arrival and clocks differ |
| Each observer's own clock | Clock provenance, declared per session |
| Conserved quantities | The Books: quantities balance in every frame |
| Frame-dependent measurements | Views: price, cost and efficiency depend on the rules applied |

The parts are inherited: double-entry bookkeeping, event sourcing, Shannon's information theory, Lamport's logical clocks and log-centred data systems. What is offered as new is the combination: one vocabulary of acts across people, machines and agents; physical resources conserved alongside money; layered context; a declared recording depth with the remainder stated; and several encodings verified to decode to one another.

### What would prove it wrong

The evidence column refers to the reference trial that preceded the Rust version.

| If this happened, the theory would fail | Postulate | Evidence |
| --- | --- | --- |
| A spelling fails to decode exactly to the record | 2 | Shown in trial: run and binary forms decoded byte for byte across mixed, cascade and meter data |
| A useful application cannot be expressed as a fold over the log | 1 | Partly shown: balances, intervals, task state, run trees, gaps and repricing rebuilt from the log alone |
| Acts cannot be expressed with the shared verbs unless profiles multiply without limit | 1, 3 | Unproven: the mapping is drafted, not tried across many domains |
| Moving context upward does not reduce tokens or processing for real readers | 3 | Unproven: bytes fall 45 to 96 percent in trial; tokens and native parse cost are not measured |

### Open questions

#### Do the shared verbs reach other domains?
{: #do-the-shared-verbs-reach-other-domains data-state="open" data-from="postulates" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The next step named in the sources is to map two outside domains, a farm and an invoice cycle, onto the verbs. Adding verbs keeps meaning comparable across systems but changes a shared vocabulary. Adding profiles keeps that vocabulary stable and risks the multiplication the third test describes.

#### Does a larger frame pay off for readers?
{: #does-a-larger-frame-pay-off-for-readers data-state="open" data-from="entry-cost" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Fewer bytes are shown. Token counts per spelling and native parse cost are not measured. A run or binary spelling that saves bytes may cost tooling and legibility.

#### Which applications are not folds?
{: #which-applications-are-not-folds data-state="open" data-from="fold" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The second test is only partly shown. The sources propose building one application purely as a view. Statistics that do not merge are the known pressure point.
