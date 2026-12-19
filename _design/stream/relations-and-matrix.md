---
---
This line of work asks whether all recorded acts can be described by a few basic questions, such as where something is, what is claimed about it, who may act and what moves, combined into a table of 128 positions. This section presents that proposal, what its tests showed, and what remains assumed. It matters because it would replace a list of verbs with a structure from which meanings are calculated. It is a design inquiry and is not part of the 24 November Rust build.
{: .plain}

### Four relations

| Relation | Question | Candidate logic | A fold keeps |
| --- | --- | --- | --- |
| in | Where is it? | Part and whole, transitive and asymmetric, with intervals | Structure |
| is | What is it? | One value per property at a position, superseded and never erased | The Register |
| may | Is it allowed to cross? | Permission, transitive only if delegated, traced to a root | Authority |
| to | What actually crosses, and how much? | Directed quantity with a unit; conserved units balance | The Books |

One candidate product explains the four from two distinctions: whether the operand is a thing or a change, and whether the question is membership or evaluation.

| | Membership in a declared region | Evaluation under an interpretation |
| --- | --- | --- |
| Thing | IN | IS |
| Change | MAY | TO |

$$
\mathrm{IN}_B(x, S) = [\,x \in \mathrm{extent}(B, S)\,] \qquad \mathrm{IS}_k(x, v, S) = [\,\mathrm{observe}_k(x, S) = v\,]
$$
{: #in-is data-kind="math" data-name="Membership and claim" data-from="unfolding-kernel-containment"}

$$
\mathrm{MAY}_P(a, \tau, S) = [\,\tau \in \mathrm{Allowed}_P(a, S)\,] \qquad \mathrm{TO}_\tau(S, S') = [\,G_\tau(S) \wedge U_\tau(S) = S'\,]
$$
{: #may-to data-kind="math" data-name="Permission and effect" data-from="in-is,unfolding-kernel-transition"}

The families overlap: membership can be written as a claim about a predicate, and permission as a claim. Each selects an operating question and contract, not an exclusive category. The product is offered as a candidate explanation and is not an established replacement for the earlier derivation from assertion and direction.

### A derivation, graded

The inquiry derives distinctions from a boundary, succession and equality, with the character set and hash chosen as constants. Its own grading is that the steps from the mark through direction, assertion, the four relations and acts, together with phase, are forced; fact or possible, frame or world, sign or substance, the crossings between rows and the fact roles are strong; self or other is promising and newest; and the naming of the pairing that yields the four relations is interpretive. Later review holds that unique derivation of the phases, the roles and the 128 meanings is not established.

### The coordinate

The model gives each position a number $$c$$ calculated from six digits, F, S, M, O, R and D, which the table below defines:

$$
c = 64F + 32S + 16M + 8O + 2R + D
$$
{: #coordinate data-kind="math" data-name="The 128-position coordinate" data-from="may-to"}

| Digit | Values |
| --- | --- |
| F | frame, about the record; or world, about the work |
| S | sign, a record of something; or substance, the thing itself |
| M | actual or possible |
| O | self, or another party |
| R | in, is, may, to |
| D | into or out of |

Two phase bits sit beside it in the entry head. The coordinate gives every cell a unique address.

$$
|\{c\}| = 2^4 \times 4 \times 2 = 128
$$
{: #count data-kind="math" data-name="Counting the addresses" data-from="coordinate"}

A unique address does not give a unique meaning. Meaning additionally needs typed operands, active definitions, a frame and evidence:

$$
\mathrm{Meaning} = \mathrm{interpret}(\text{coordinates},\ \text{operands},\ \text{definitions},\ \text{frame},\ \text{evidence})
$$
{: #meaning data-kind="math" data-name="Interpreting a position" data-from="coordinate"}

with a result that is a typed operation or claim, ambiguous, or invalid.

Each split must earn its bit: two cases alike in every other coordinate must differ in some calculable consequence. Finding two different verbs is not enough.
{: #earn data-kind="logic" data-name="Every bit must earn its place" data-from="count"}

### Filling the table

In the digest's table, 51 ZAKO verbs sit at positions, 35 positions carry proposed names and 42 are open. Thirteen ZAKO verbs are not positions: most are the sample phase of a position, or a possible thing becoming fact.

Direction does not make mutual inverses: leaving is not always the undoing of opening, and an amendment may replace a claim without negating it. Some named activities hold more than one fact. A quote or an invoice is an actual communication carrying a possible or conditional outcome, so a single position for the whole activity can conflate layers.

An entry in this model is a bundle: one main fact from the position plus attached facts, each with its own modality, holding four roles of subject, object, kind and measure. The role decides how a value is encoded.

### What the tests showed

On a corpus of 75 real entries:

| Test | Result |
| --- | --- |
| Round trip byte for byte | 74 of 75; the exception is the conformance case that is non-canonical by design |
| Verb names recovered without labels | 75 of 75 |
| Every key given a role | All, 27 of them as properties named by the key |
| Books rebuilt from flow facts alone against current rules | Identical |

The test forced changes: names belong to a position and a phase together; fact or possible belongs to each fact; and a few keys need better roles. These results concern the model and its corpus, and do not show coverage of every domain.

### Where generations differ

The version 1 byte holds a verb and a phase. The model holds a 128-position coordinate and a phase. A further proposal stores six bits and derives the context. The compact header draft carries a seven-bit position. These belong to different generations, and no migration or final layout is approved. Exploring how they correspond, and what each one makes easy or impossible, is active work.

A 128-position map is a semantic coordinate. ASCII includes control codes and DEL, so it is not by itself a printable byte format.
{: #not-transport data-kind="logic" data-name="A coordinate is not a spelling" data-from="count"}

### Open questions

#### Can all 128 be inhabited?
{: #can-all-128-be-inhabited data-state="open" data-from="count" data-disposition="open" data-citation="96 initiable + 32 secondary; inhabitation evidence partial"}

Establishing a position needs a typed signature, a contextual interpretation, an admissibility rule, an evidence requirement and an example. An empty cell may be a meaningful restriction, but a claim of 128 usable types requires an inhabitant for each.

#### Can the stored bits recover the context?
{: #can-the-stored-bits-recover-the-context data-state="open" data-from="meaning" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Deriving frame, sign and self or other from six stored bits needs a stated function over a defined domain, with counterexamples and an ambiguity policy. Success on a corpus is evidence and not a proof.

#### What happens across row boundaries?
{: #what-happens-across-row-boundaries data-state="open" data-from="coordinate" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Sensing, actuating, anticipating, realising, recording and enacting connect positions. Anticipation builds a forecast from evidence and assumptions; realisation links an earlier possibility to an observed result. Flipping a bit supplies none of the evidence or authority these need.

#### How do Pairs' account relations map?
{: #how-do-pairs-account-relations-map data-state="open" data-from="may-to" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Fourteen financial pairs plus two controls and sixteen later flow archetypes are related models whose equal code widths do not give equal meanings. Exact mappings, units and versions are needed.
