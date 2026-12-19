---
---
Stream began with a practical question: could one simple record show what people, machines and AI agents did, and what it cost, well enough that boards, histories and accounts could all be rebuilt from it? This section sets out what already existed, what was found to be wrong with it, and what was measured first. It matters because most later decisions answer one of these early findings.
{: .plain}

### The inquiry

The work opened as a continuation toward "an ultimate logging standard", from an earlier study of two repositories: Workwarrior, and MobileOS, which holds the ZAKO work. The direction reached by then was a journal with Workwarrior's readable event structure, ZAKO's vocabulary, BitPads' compact framing and BitLedger's accounting discipline. A machine, person or process would write a small record, whose type determines what it claims, what context it needs and what the journal must check before accepting it.

Workwarrior's Stream already wrote one occurrence per line:

```
<timestamp> <OP> <action> <object> <ctx_json>
```

Its lenses derived sequences, intervals, boards, transitions and densities from that one file. Three properties made it unfit as a journal of record:

| Limitation | Effect |
| --- | --- |
| Ingest deduplicated on timestamp, OP, action and object | A second actor at the same second could be lost |
| Intervals were paired by object alone | Overlapping work was reconstructed wrongly |
| Ingest sorted the file in place and a reset truncated it | History was rewritten |

BitPads contributed framing that states context once. BitLedger contributed a compact accounting component and a balance check across a group. ZAKO contributed shared meanings: a Codebook of 64 verbs in 8 blocks <!-- retain-historical: ZAKO codebook, not Stream gen-spec-2 (128 positions, 96 initiable + 32 secondary) -->, domains, quantity types and account pairs.

### Claims are harder than shapes

Mapping fields between these systems was easy. Mapping what they assert was not. A Workwarrior punch-out says an interval ended, while ZAKO's FINISH says a work item was completed, and an operator can leave a machine while the job stays open. The actor is also not always the recorder: a host may record an act performed by an agent, so a record must be able to keep both.

### The test set before the design

The architecture was given a failure scenario to survive: an agent or machine run with an offline recorder, a duplicate upload, a late observation, overlapping activities and one corrected posting.

Discard every projection and replay. The same history and balances must return, the overlap must be preserved, gaps accounted for, and the correction traced to its evidence. A compact form must pass the same test after decoding.
{: #replay-test data-kind="logic" data-name="The replay test" data-from="relativity-of-data-fold"}

Run against the shipped Workwarrior code, the scenario showed two overlapping shifts of 20 and 40 minutes reported as one 10-minute interval, and a third operator's punch silently dropped. The trial journal kept all three, and reported the unclosed punch as open without closing it on anyone's behalf.

Testing also found a gap in the first draft. Rejected submissions consumed producer sequence numbers without leaving a trace, so "rejected" could not be told from "never arrived". The rule that followed, that a rejection is itself written to the journal, survives in version 1 as an ACK entry carrying `refused`.

A compact form is valid only if it decodes to the canonical lines byte for byte, and its size is counted over the whole batch.
{: #compact-validity data-kind="logic" data-name="When a compact form is valid" data-from="replay-test"}

### Where the bytes go

The aim was then stated more sharply: to find the smallest meaningful act, especially of an AI agent whose single instruction fans out into thousands of actions, and to understand how resources are allotted and what they cost within time. Recording everything is impossible. Before choosing an encoding, the canonical lines of the trial journal were measured:

| Part of the line | Share |
| --- | --- |
| JSON key names and syntax | 26.2% |
| Recorder and actor identifiers, repeated on every line | 13.4% |
| Digests, legs, reasons and other values | 37.6% |
| Timestamp | 8.3% |
| Object | 6.6% |
| Action word | 4.9% |
| Op letter | 1.5% |

The op letter was already as small as it could be, so a richer alphabet for it alone could not deliver the aim. The savings lay in stating context once, fixing field positions by record type so key names disappear, and writing time as a difference from the previous row. On a thousand meter readings, canonical lines took 110,728 bytes, gzip of those lines 7,514, a readable run form 3,923, that run form compressed 1,342, and a packed binary block 888. Gzip is the honest storage baseline: the run form earns its place by staying readable to people, shell tools and models without decompression.

### The act

The unit worth recording is an interval with an actor, a kind, an object and a vector of resources:

$$
\mathrm{act} = (t_{\text{start}},\ t_{\text{end}},\ \text{actor},\ \text{kind},\ \text{object},\ \mathrm{use}\{\text{quantity}: \text{amount}\},\ \text{evidence})
$$
{: #act data-kind="math" data-name="The act" data-from="replay-test"}

A point event is an act of zero length. An open and close pair is one act written in two halves, which keeps work in progress visible and makes a missing close evidence of a crash.

Time is the envelope and is not consumed. Wall time does not add under concurrency: two calls running side by side for 10 seconds took 10 seconds. Energy, CPU time, tokens, material and money do add, and they balance.
{: #time-envelope data-kind="logic" data-name="Time does not add; resources do" data-from="act"}

Acts nest, from project and task down to tool call, process and system call. A stream declares the deepest level it records one by one. Below it, conserved quantities roll into the parent, unrecorded acts are counted, and the remainder between a parent and its recorded children is stated per quantity. A negative remainder is reported as over-attribution and never clamped. In the trial agent task every token was accounted for, and 2.5 CPU-seconds and about 55 joules fell between the recorded steps: the agent's own overhead, visible as a number. A `~` prefix marks an estimate, and anything mixed with an estimate becomes one.

### What later work replaced

The first draft keyed record types as `OP.action` and added new op letters for measurement, ledger and run records. Verbs with a phase replaced both. Glyphs proposed for actions survive as phase marks and display aliases.

### Open questions

#### Do shorter spellings cost fewer tokens?
{: #do-shorter-spellings-cost-fewer-tokens data-state="open" data-from="compact-validity" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

A tokenizer merges common words, so `start` may cost one token where `B(` costs two. Savings probably follow the dropped keys and identifiers more than the glyphs. Measuring this needs a provider's token-counting interface, and was not done.

#### What does native parsing cost?
{: #what-does-native-parsing-cost data-state="open" data-from="compact-validity" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The Python run-form decoder was two to three times slower than a C-backed JSON parser. A fair comparison needs native code on both sides.

#### Which source definition wins where specifications disagree?
{: #which-source-definition-wins-where-specifications-disagree data-state="open" data-from="act" data-disposition="answered" data-citation="gen-spec-2 adopted/frozen f43a4b4 is current; cite spec"}

The inherited specifications disagree on some verb numbers and on the meaning of the direction bit. Choosing one keeps compatibility with part of the earlier work; defining afresh frees the design and breaks that link.
