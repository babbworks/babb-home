---
---
The current line of inquiry asks whether the reader could start very small and learn its own vocabulary from the record, checking and approving each new definition before it takes effect. This section sets out that idea, what it would still have to take as given, and what has and has not been shown. It matters because it could change where the boundary lies between fixed rules and recorded ones. None of it is part of the 24 November Rust build.
{: .plain}

### What is being sought

A small fixed reader that acquires executable vocabulary through recorded, checked and authorized definitions. Later expressions become meaningful because earlier accepted ones established the relationships and operations they invoke, so the log would preserve both the work and the development of the rules that interpret it.

Three beginnings stay distinct. The formal beginning is an initial expression and permitted transformations. The machine beginning is an interpreter able to represent and run them. The organizational beginning is the trust and governance under which records and activations are accepted. An empty formal state still presupposes the calculus that interprets it.

The reader supplies parsing, reference resolution, matching, substitution, equality, evaluation, admission, staging and atomic commit. These are not created from nothing.
{: #supplied data-kind="logic" data-name="What the reader must be given" data-from="kernel-identity-core-rules"}

### A candidate formal beginning

$$
E ::= \mathrm{empty} \mid \mathrm{enclose}(E) \mid \mathrm{beside}(E, E)
$$
{: #expressions data-kind="grammar" data-name="Enclosure and juxtaposition" data-from="supplied"}

Both constructors are supplied; they are not derived from the existence of a mark. Nesting then makes containment inspectable in the representation itself:

$$
\mathrm{in}(a, b) \iff \exists k \ge 1 : \mathrm{parent}^{k}(a) = b
$$
{: #containment data-kind="math" data-name="Containment from construction" data-from="expressions"}

For a finite rooted tree this relation is transitive and irreflexive. It stays so only while later updates preserve acyclicity and a single parent. It establishes tree containment and not multiple memberships or overlapping scopes.

Occurrence identity differs from equal shape, location and label: two equal enclosures remain two occurrences.

$$
\mathrm{shape}(a) = \mathrm{shape}(b), \qquad a \ne b
$$
{: #occurrence data-kind="math" data-name="Identity precedes naming" data-from="expressions"}

### Change relative to a boundary

With $$m_B(x, S)$$ equal to one when $$x$$ is inside boundary $$B$$ in state $$S$$ and zero otherwise, an event from $$S$$ to $$S'$$ has the signed effect

$$
\delta_B(x, e) = m_B(x, S') - m_B(x, S)
$$
{: #membership-change data-kind="math" data-name="Entry and exit" data-from="containment,occurrence"}

For additive quantities with effect vector $$\delta_e$$, and $$b$$ selecting the disjoint accounts inside the boundary,

$$
\Delta_B(e) = b^{\mathsf{T}} \delta_e, \qquad \delta_e = q(e_j - e_i),\quad \mathbf{1}^{\mathsf{T}}\delta_e = 0
$$
{: #boundary-effect data-kind="math" data-name="One event, read from a boundary" data-from="membership-change,relativity-of-data-legs-sum"}

A transfer is a loss to the sender, a gain to the recipient and zero net change in a boundary holding both. Membership change is not automatically resource transfer: copying information, permissions, quantities and claims have different laws.

### Definitions that wait

```
definition proposal -> check -> recorded result -> authorized activation
                                                       |
                                                       v
                                      later expressions can invoke it
```
{: #lifecycle data-kind="grammar" data-name="From proposal to activation" data-from="supplied"}

A definition may be recorded, checked, authorized, active, applicable and invoked, and these differ. A rule such as

$$
\mathrm{principal}(x) \leftarrow \mathrm{entity}(x) \wedge \mathrm{binding\_verified}(x, c)
$$
{: #principal data-kind="logic" data-name="A concept that can wait" data-from="lifecycle"}

infers nothing until activated, may then apply to nothing until supporting facts arrive, and grants no capability by being true. The predicate's name does not create authenticity.

The candidate language has eight expression forms: relation, rule, action, activate, invoke, fresh, emit and retire. Eight forms are not eight elementary instructions.

### Why inference stops

Allow positive recursive rules with fixed arities, require every variable to be bound by a premise, and forbid fresh identities, generated numbers and new nested terms. With a finite set of values $$D$$ there are at most

$$
N = \sum_{p} |D|^{\mathrm{arity}(p)}
$$
{: #finite-closure data-kind="math" data-name="Finite closure" data-from="principal"}

ground tuples, and each productive step adds a new one, so closure reaches a fixed point. This shows termination under those restrictions and says nothing about efficiency. Exceeding a work limit is its own outcome and is never read as false.

### Guarded change

An action is described by a guard $$G_e$$, which says when event $$e$$ may take state $$S$$ onward, and an update $$U_e$$, which says what the next state $$S'$$ is:

$$
S \xrightarrow{e} S' \iff G_e(S) \wedge S' = U_e(S)
$$
{: #transition data-kind="math" data-name="Guard and update" data-from="lifecycle"}

Guards read the completed state before the action; effects are staged together and accepted only if constraints hold. A grant created by an action cannot satisfy that action's own check. A proposed unification of effects consumes exact live occurrences $$C$$ and produces fresh ones $$A$$:

$$
B_{\text{next}} = (B_{\text{current}} \setminus C) \cup A
$$
{: #consume-produce data-kind="math" data-name="Consume and produce" data-from="transition,occurrence"}

For balances consumed and produced this way, conservation follows from the paired form:

$$
(x - q) + (y + q) = x + y
$$
{: #conservation data-kind="logic" data-name="Conservation under transfer" data-from="consume-produce,boundary-effect"}

A definition activated at position $$n$$ takes effect for later positions, and later rules never authorize earlier acts.
{: #prefix data-kind="logic" data-name="No retroactive authority" data-from="lifecycle,kernel-identity-core-rules"}

### Two candidate readers

The first keeps a general finite rule engine, so recursive relations such as containment are declared as data, at the cost of fixed-point computation, dependency maintenance and complete-scope absence. The second keeps only acyclic definitions and a bounded walk over a single-parent forest. It can reproduce the worked transcript, but would not accept the same definitions: a recursive rule becomes a traversal. The first remains the reference until the narrower one is shown to suffice. No measurements compare them.

### What is shown and what is not

| Observation | Standing in the sources |
| --- | --- |
| Containment laws follow from construction | Deduction, for a finite tree with constraints preserved |
| Gain and loss are boundary-relative | Deduction, for the membership or additive model |
| Finite positive closure terminates | Argument under stated restrictions |
| A reader acquires vocabulary from prior definitions | Constructive design within the evaluator's fixed power |
| Authority and root trust arise from distinctions | Not established; trust is supplied |
| The seed is the smallest possible | Not established |
| The Books fit the current language | Incomplete; exact aggregation needs specification |

The eight worked examples are manual reasoning, not executed conformance results.

### Open questions

#### Is recursion worth its engine?
{: #is-recursion-worth-its-engine data-state="open" data-from="finite-closure" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

General positive recursion expresses arbitrary declared relations and requires closure and retraction handling. Bounded traversal is smaller and cannot express multiple-parent membership or recursive delegation without further constructions.

#### When may absence support a conclusion?
{: #when-may-absence-support-a-conclusion data-state="open" data-from="transition" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Only within an explicitly complete scope; a partial replica must answer unknown. How completeness is declared across logs is not settled.

#### What is the smallest bootstrap grammar?
{: #what-is-the-smallest-bootstrap-grammar data-state="open" data-from="lifecycle" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

The examples use readable pseudocode. Canonical tokens, references, types, errors, limits and a complete sealed transcript are still to be written.

#### Which mechanisms are fixed?
{: #which-mechanisms-are-fixed data-state="open" data-from="supplied" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Older descriptions preload containers, roles or meanings; the newer proposal supplies general admission machinery and defines more later. Every move of a capability into definitions may enlarge the interpreter that reads them.
