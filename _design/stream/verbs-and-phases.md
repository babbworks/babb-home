---
---
To compare what people, machines and agents do, Stream names every act from one shared list and marks whether it is a moment, a start, a finish or a reading. This section explains that choice, what it replaced, and the role left for the single letters used before. It matters because sums across very different workers only mean something if the words for their acts are the same.
{: .plain}

### State meaning once, at the widest scope

The governing principle is to state each piece of meaning at the widest scope where it holds. Per-entry context is only what nothing upstream already says. ZAKO's codebooks are the widest scope available: agreed once for every system, and free per entry. The more of a record's meaning its type carries, the less each record has to carry.

A type therefore implies its claim and how it is validated, the shape and order of its payload, its unit, whether it is measured or estimated, the direction of a transfer, its privacy rules, and which views use it. The journal's own acts are verbs too, so the log describes itself in its own vocabulary.

Each fact is stated at the widest scope where it holds, and a recurring note is promoted upward into the Codebook or the Register.
{: #widest-scope data-kind="logic" data-name="State meaning at the widest scope" data-from="relativity-of-data-entry-cost"}

### Separating two meanings

Workwarrior's op letters mixed which subsystem wrote a record with what kind of act it was. The type separates them. A **verb** says what kind of act, universally. A **phase** says where in the act the entry falls. The domain is declared per run.

$$
\tau = (\varphi \ll 6)\ \mathbin{\text{OR}}\ v \qquad \varphi \in \{0,1,2,3\},\ v \in \{0,\ldots,63\}
$$
{: #type-space data-kind="math" data-name="The type space" data-from="entry-grammar-type-byte"}

Four phases over the earlier 64 verbs gave 256 types, exactly one byte <!-- retain-historical: pre-gen-spec-2 -->. Gen-spec-2 has 128 positions (96 initiable + 32 secondary); this section is reviewed against gen-spec-2 with the block table retained as design history. The verb is itself structured as $$v = 8 \cdot \mathrm{block} + \mathrm{index}$$.

| Block | Covers | Verbs |
| --- | --- | --- |
| 000 System | Machines and power | POWER_CHANGE, MODE_CHANGE, GATE, RESTORE, CALIBRATE, ASSIGN_CLASS, SUSPEND, RESUME |
| 001 Identity | Who and what exists, and authority | GRANT, REVOKE, DELEGATE, EXPIRE, CREATE, BIND, ATTEST, VERIFY |
| 010 Structural | The record itself | OPEN, CLOSE, JOIN, LEAVE, REMOVE, COMMIT, AMEND, DISPUTE |
| 011 Exchange | Dealings between parties | SEND, RECEIVE, ACK, INVOICE, PAY, QUOTE, AGREE, COMPLETE |
| 100 Work | Jobs and tasks | ASSIGN, START, PROGRESS, FINISH, INSPECT, REPORT, EXPENSE, TRAVEL |
| 101 Observe | Noticing and measuring | OBSERVE, NOTE, JOURNAL, CAPTURE, MEASURE, ESTIMATE, COMPARE, ALERT |
| 110 Schedule | Time and plans | SCHEDULE, RESCHEDULE, CANCEL, REMIND, TRIGGER, RECUR, ATTEND, DELEGATE_EVENT |
| 111 Learning | Agents and automation | QUERY, RESPOND, ACT, DEFER, LEARN, TEACH, RECOMMEND, AUTOMATE |

### Why the phase earned its own dimension

The phase resolved a concrete failure. A punch-out ends an interval of presence; it does not complete a work item. With a phase, presence is ATTEND with a begin and an end, and neither half claims FINISH. A model call is QUERY begin and end, a tool call is ACT begin and end, and a meter reading is a MEASURE sample.

ZAKO's own paired verbs, START and FINISH, OPEN and CLOSE, are kept as instant claims about a lifecycle.

An end-phase entry says an interval finished. It does not say that the work item succeeded or was completed; that is a separate claim.
{: #phase-claim data-kind="logic" data-name="What a phase does not claim" data-from="type-space"}

### What universality buys

Because every act carries the same verb axis, one view can total energy, CPU time, tokens and wall time by verb across people, machines and agents: energy spent on QUERY against ACT, or time on ATTEND against PROGRESS. The codebook serves as an instrument for studying efficiency as much as for compression.

### Letters become profiles

Once verbs carry what an act is and phases carry how it sits in time, single letters lose four jobs: naming the kind of act, marking open or close, setting the domain and defining the payload. They keep the role of a **profile**: a local dialect of a universal verb, declaring pairing rules, required details, privacy, a state machine or the view it feeds. ATTEND means one thing for a punch clock and another for a meeting.

A profile is a single uppercase letter that adds local rules to a universal verb.
{: #profile data-kind="definition" data-name="Profile" data-from="type-space"}

| Letter | Becomes |
| --- | --- |
| T | Profile for work items |
| B | Presence: ATTEND paired by interval |
| F | State changes against a declared state machine |
| D | Derived signal series, restricted |
| A | NOTE |
| H, S | Retired; their jobs pass to the log's own verbs |

The recommendation followed is one meaning per letter. A printable block-letter code for verbs was proposed and then argued against, because it would give letters a second meaning. New meaning goes into verbs first, and a letter is added only for a genuinely local set of rules.

### The 24 November Rust build
{: #version-1 data-version="v0a"}

The Rust kernel implements the byte as `phase << 6 | code` and the type token as an optional profile letter, a colon, the verb name and a phase mark. ZAKO's Codebook uses ASSIGN and DELEGATE twice each, so 0x05 is `ASSIGN_CLASS` and 0x37 is `DELEGATE_EVENT`, and mapping to ZAKO is always by code.

### Open questions

#### Do 128 positions cover enough domains?
{: #do-64-verbs-cover-enough-domains data-state="open" data-from="type-space" data-disposition="superseded" data-citation="128 positions 96+32 gen-spec-2; rewrite question to 128 coverage"}

Whether the verbs cover domains beyond those tried is listed as unproven. Growing the verb list keeps acts comparable and changes a vocabulary the kernel names. Growing profiles keeps the kernel stable and risks dialects that no shared view can compare.

#### Which further families deserve a letter?
{: #which-further-families-deserve-a-letter data-state="open" data-from="profile" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Candidates raised include waiting, commitment, power, identity, hand-off, verification and output. A family needs a claim that views select as a group, a shared replay behaviour, and context the letter implies. Several candidates rediscover ZAKO's own blocks, which argues for a single namespace and exposes letter collisions with Workwarrior.

#### Should case say how a value is known?
{: #should-case-say-how-a-value-is-known data-state="open" data-from="type-space" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

One proposal used uppercase for observed and lowercase for derived at no cost in size. The kernel instead has distinct verbs such as MEASURE and ESTIMATE and a `~` marker on quantities, and its profiles are uppercase only.
