---
---
A record is trustworthy if changes to it can be detected, repeated submissions do not count twice, and anything missing shows up. This section explains the seals that link each part of the log to the one before, the receipts returned to whoever writes, and the checks every program should agree on. It matters because all derived figures inherit the integrity of the log and no more.
{: .plain}

### Position is the anchor

An entry's address is its segment and sequence number, both counted from one. It is implied by position and never stored on the line.

$$
\mathrm{address} = \text{segment} : \text{sequence}, \qquad \text{segment} \ge 1,\ \text{sequence} \ge 1
$$
{: #address data-kind="math" data-name="Address" data-from="relativity-of-data-postulates"}

### Seals

A seal's hash covers every byte of its segment before the seal line, the preamble included. The chain value then binds it to everything earlier.

$$
d_k = \mathrm{SHA256}(\text{bytes of segment } k \text{ before its seal})
$$
{: #segment-digest data-kind="math" data-name="Segment digest" data-from="address"}

$$
c_k = \mathrm{SHA256}(\mathrm{hex}(c_{k-1}) \Vert \mathrm{hex}(d_k)), \qquad \mathrm{hex}(c_0) = \underbrace{00\ldots0}_{64}
$$
{: #chain data-kind="math" data-name="The chain" data-from="segment-digest,kernel-identity-identity"}

A segment after a seal begins with an OPEN of kind `segment` carrying `prev`, the previous chain value.

Changing any earlier byte changes that segment's digest and every chain value after it, so alteration is detectable by recomputation. Detection depends on comparing against a chain value held or trusted elsewhere.
{: #tamper data-kind="logic" data-name="What the chain detects" data-from="chain"}

### Receipts and retries
{: data-version="v0a"}

Each submission gets one of three receipts:

| Receipt | Meaning |
| --- | --- |
| Accepted, with an address | Written at that address |
| Duplicate, with the original address | A retry of something already accepted |
| Rejected, with a reason | Refused; journaled as an ACK when the submission carried a retry identity |

Retry identity is the pair of recorder and producer sequence number, so two identical things that really happened twice remain two entries. Because a refusal is journaled, a retry receives the same answer and the gap view counts the number as received. See [when two submissions are one retry](#relativity-of-data-retry) and [a recorder's gaps](#relativity-of-data-gaps).

A claim is checked only for what it states on its own, so a valid record that arrives late is accepted and views report any historical contradiction. Postings and corrections are the exceptions.
{: #late-valid data-kind="logic" data-name="Late is not invalid" data-from="address"}

### Replay

All state other than the log is derived. The 24 November Rust build rebuilds it when a log is opened, using the same function that folds each new entry, and can recompute every seal and chain value and list the problems found. The kernel interpretation rule governs replay: each entry is read under the declarations in force at its position.

$$
\mathrm{state}_n = \mathrm{apply}(\mathrm{state}_{n-1},\ \mathrm{address}_n,\ e_n)
$$
{: #apply data-kind="math" data-name="One fold for writing and replay" data-from="relativity-of-data-fold,address"}

External effects are not repeated by replay. The design vision asks that they carry dispatch, idempotency, receipts and reconciliation, so that rebuilding state never performs an action again.

### Agreement between implementations

Conformance logs fix what a correct reader reports.

| Case | Expected |
| --- | --- |
| `01-minimal` | ok |
| `02-sealed` | ok |
| `03-tampered` | verification: body hash mismatch in segment 1 |
| `04-not-canonical` | refused on opening: not in canonical form |
| `05-unknown-kernel` | refused on opening: not this kernel |
| `06-broken-chain` | verification: segment 2 does not open with the previous chain |

Every implementation of the kernel runs these cases. Two that pass the same cases agree on what a valid log is.
{: #conformance data-kind="logic" data-name="Agreement by conformance logs" data-from="chain,entry-grammar-canonical"}

### Limits of the 24 November Rust build
{: #limits-of-version-1 data-version="v0a"}

There is one writer per log directory. The full Register and index are held in memory. Closes are verified by recomputing from the start of the log.

### Open questions

#### Who witnesses the chain?
{: #who-witnesses-the-chain data-state="open" data-from="chain,tamper" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

A chain shows that bytes match a chain value. Someone who can rewrite the whole log can also recompute the chain. Signing seals, publishing chain values or exchanging them between parties each add a witness, at the cost of keys or counterparties. Initial trust and integrity profiles are listed as contracts still to be written.

#### More than one writer
{: #more-than-one-writer data-state="open" data-from="address" data-disposition="open" data-citation="one-writer-per-board standing; multi-writer unproved"}

A single writer gives a total order for free. Several writers need either coordination before append or separate logs reconciled afterwards, which raises the questions of causality across logs.

#### Verifying a long history cheaply
{: #verifying-a-long-history-cheaply data-state="open" data-from="apply" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Recomputing from the start is simple and complete. Checkpoints bound the work and become something that must itself be verified.
