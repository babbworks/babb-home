---
---
The Books are Stream's accounts. They answer where every unit of energy, computing time, material, money or working hour came from and where it went, without anyone ever writing a balance down. This section explains how movements are recorded or inferred, how periods are sealed, and how spare capacity and waste become visible. It matters because this is where the record turns into decisions.
{: .plain}

### What the Books are made of

| Part | What it is | Declared in |
| --- | --- | --- |
| Unit | A kind of quantity, with a dimension and base unit | Register |
| Account | A place a quantity sits or passes through | Register |
| Book | A boundary of accountability, such as an entity, site or project | Register |
| Pool | An account that supplies: host energy, a token allowance, shift hours, cash | Register, named per run |
| Movement | A signed amount between accounts | Log entries |
| Close | A sealed period, committed by hash | A log entry |

A balance is kept per book, account and unit. Account roles are sources and pools, activities, stocks, outputs and parties.
{: #balance-key data-kind="definition" data-name="Balance, per book, account and unit" data-from="relativity-of-data-legs-sum"}

### Five rules

1. Entries carry movements, never balances.
2. Each transaction balances on its own, per unit. Two errors in one upload cannot cancel, and units never convert implicitly.
3. Conversion is not pricing.
4. A Close commits by hash.
5. Corrections append.
{: #book-rules data-kind="logic" data-name="The five rules of the Books" data-from="relativity-of-data-legs-sum"}

### Two kinds of movement

An **explicit posting** is an entry whose whole claim is a transfer, such as buying material or allotting a budget. It carries legs that balance per unit:

```
inv:raw −100 kg  →  inv:product +92 kg, inv:scrap +8 kg
```

$$
(-100) + 92 + 8 = 0 \quad [\mathrm{kg}]
$$
{: #transformation data-kind="math" data-name="A balanced transformation" data-from="book-rules"}

An **implied posting** comes from an act. When a span closes with a `use` map and its run declared a `pool`, the movement from the pool to the activity is already fully stated. The Books derive it and nothing extra is written. Consumption is the most frequent movement, so it costs no extra bytes.

For an end-phase entry with `use` and `pool`, each quantity $$q$$ of unit $$u$$ posts $$-q$$ to the pool and $$+q$$ to the activity: the entry's `account` if given, else its object.

$$
\Delta B(\text{pool}, u) = -q \qquad \Delta B(\text{activity}, u) = +q
$$
{: #implied-posting data-kind="math" data-name="Implied posting from use" data-from="balance-key,entry-grammar-line"}

### Conversion and price

A conversion stays within one dimension and always holds, such as 1 kWh = 1000 Wh, so it belongs in the Register. A price crosses dimensions and is contingent, such as an hour being worth a sum of money, so it belongs in a view. Changing a price never touches the Books.
{: #conversion-price data-kind="logic" data-name="Conversion is not pricing" data-from="book-rules"}

Each value stays marked as **measured** (a meter, a counter, an API usage report), **estimated** (`~`, such as a run's share of host energy) or **settled** (confirmed by a counterparty, such as an invoice). An invoice supersedes a provisional charge and the difference shows as a correction. In the 24 November Rust build a balance is flagged estimated if any contribution to it was.

### Closing a period
{: data-version="v0a"}

A Close hashes a book's balance table up to an address. The table is canonical text, one line per account and unit, sorted, with zero balances kept:

```
account<TAB>unit<TAB>[~]quantity
```
{: #balance-table data-kind="grammar" data-name="The balance table" data-from="balance-key"}

$$
C = \mathrm{SHA256}(\mathrm{table}(\text{book},\ \text{upto}))
$$
{: #close-hash data-kind="math" data-name="What a Close commits to" data-from="balance-table,relativity-of-data-balance-at-position"}

The COMMIT entry names the book, the address and that hash, and restates no balance. Anyone can replay to the address and compare. If the table were hashed as a tree, one account's balance could be proven without revealing the others; that is a design option, not what the 24 November Rust build computes. The recommended treatment of a late entry for a closed period is an adjustment posted in the open period that references the closed one.

### Spans, remainders and ratios
{: data-version="v0a"}

The 24 November Rust build pairs begin and end entries into spans in occurrence order. Pairing is by `run` when present, otherwise by verb, object and actor, and never by object alone. A second begin on an open interval and an end with no begin are reported.
{: #pairing data-kind="logic" data-name="How intervals are paired" data-from="book-rules"}

For each closed span, the view reports what its children account for, the remainder left below the recorded depth, and any quantity the children claim beyond the parent's use. See [use nests with a remainder](#relativity-of-data-remainder) and [utilisation and parallelism](#relativity-of-data-utilisation).

A worked agent task from the reference trial:

| Span | Wall | CPU | Energy | Tokens in / out |
| --- | --- | --- | --- | --- |
| Task, measured at the host | 60 s | 41.0 s | 610 J | 18,000 / 2,400 |
| Model call 1 | 4.2 s |  |  | 12,000 / 900 |
| Tool call 1, 412 sub-acts unrecorded | 35.5 s | 33.1 s | ~480 J |  |
| Model call 2 | 3 s |  |  | 6,000 / 1,500 |
| Tool calls 2 and 3, in parallel | 8 s, 10 s | 5.4 s | ~75 J |  |
| Remainder: the agent's own overhead |  | 2.5 s | ~55 J | 0 / 0 |

### Capacity and allotment

People's hours, machine uptime and an agent's budget are conserved capacity, flowing from an actor's pool into the work clocked against it. Wall time is not conserved: elapsed time differs from time spent out of someone's capacity.

A budget is an explicit posting from a pool to an allotment account, and consumption draws against it.

$$
\text{variance} = \text{allotted} - \text{used} \qquad \text{headroom} = \text{capacity left in a pool}
$$
{: #allotment data-kind="math" data-name="Variance and headroom" data-from="implied-posting"}

With output per unit of input, these are the figures that let the people running an undertaking keep output steady on less input, or put surplus to work. Because the class of resource is recorded, whether a step needed a larger model or machine can be computed instead of guessed.

### Open questions

#### One person on two machines at once
{: #one-person-on-two-machines-at-once data-state="open" data-from="pairing,allotment" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Overlapping capacity can be split between the machines or flagged as counted twice. The recommendation is to flag it unless a declared rule says how to split, because splitting silently invents an allocation. Flagging makes someone decide, and leaves totals over-attributed until they do.

#### Closing without replaying everything
{: #closing-without-replaying-everything data-state="open" data-from="close-hash" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The 24 November Rust build verifies a Close by recomputing from the start of the log. Verifying from a checkpoint would bound the cost and requires the checkpoint itself to be trusted.
