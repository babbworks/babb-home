---
---
People and AI agents increasingly share work, and someone has to be able to say later who proposed what, who approved it, what was actually done and what it cost. This section sets out how that work is recorded today, how an interface could be drawn directly from the record, and the proposals for keeping approval and outcome distinct. It matters because trust between people and agents depends on those distinctions.
{: .plain}

### An agent recorded like a factory
{: data-version="v0a"}

An agent given one task may make dozens of model and tool calls, each hiding many more actions. Stream records it as acts with identities, parents and resource use, down to a declared depth. Each unit of work is an interval: a task, a model call or a tool call. The host records on the agent's behalf under a grant, so an entry carries both who acted and who wrote it down.

When a span closes its entry carries what it consumed as separate evidence: tokens from the model service's usage report, CPU time from the operating system, host energy measured or estimated, and remote model energy as an estimate unless the provider supplies evidence.

### Distinctions to keep
{: data-version="none" data-state="proposed"}

Review of the human and agent case argues that the strongest prospective contribution is a durable, attributable history of work across changing people, models, tools, sessions and interpretations.

Proposal, approval, dispatch, receipt, observation, acceptance and settlement are different events. An accepted record is not thereby a true claim about the outside world, and a successful tool response does not verify completion.
{: #distinctions data-kind="logic" data-name="Seven things that are not one" data-from="authority-and-packs-actor"}

Authority is checked at consequential execution, against current scope and resource availability, and an approval binds the exact proposal and its constraints.
{: #approval data-kind="logic" data-name="Approval binds a proposal" data-from="distinctions"}

External effects need records of intent, dispatch, receipt and unresolved outcome. Replaying state never dispatches an effect again.
{: #effects data-kind="logic" data-name="Replay never repeats an effect" data-from="distinctions,integrity-and-replay-apply"}

An agent's context should be a view, specific to the task and principal, of a named history prefix with policy versions and supporting addresses. A summary written by a model is an attributed artifact; it is not assumed to be deterministic. Concurrent agents need explicit ordering, causal references, atomic reservations where necessary, and conflict handling. Files need content identity, versions, provenance, availability, retention and access policy, since a digest alone does not make a file available.

### Three questions about the future
{: data-version="none" data-state="proposed"}

The same state can answer which actions are enabled now:

$$
E(S, K, a) = \{\, x \mid \mathrm{authorized}(K, S, a, x) \wedge \mathrm{preconditions}(K, S, x) \,\}
$$
{: #enabled data-kind="math" data-name="Enabled actions" data-from="approval"}

where $$S$$ is the state, $$K$$ the active definitions, $$a$$ the actor and $$x$$ a candidate action. A second question iterates the transition relation to find what is reachable under stated assumptions and bounds. A third asks what is likely:

$$
P(\text{future} \mid \text{history},\ \text{assumptions},\ \text{model version})
$$
{: #likely data-kind="math" data-name="Likely outcomes need a model" data-from="enabled"}

Logical admissibility alone supplies no probabilities. A stored forecast records its starting prefix, model, assumptions, horizon and uncertainty, and later its outcome, so it can be assessed without rewriting what it was based on.

Cost is judged per accepted outcome, including review, rework and recovery, with unlike units kept apart until an explicit valuation rule applies.

### An interface from the primitives
{: data-version="none" data-state="proposed"}

Every element on screen is a primitive made visible, and nothing in the interface exists that is not in the log, the Codebook, the Register or a view.

| Primitive | On screen |
| --- | --- |
| Verb | An action: button, command, gesture or voice phrase |
| Phase | The kind of control: instant is a button, begin and end a running toggle, sample a gauge |
| Object | A card, picker entry or row |
| Payload layout | A form with exactly the needed fields, typed by unit |
| Grant | What each person or agent can see and do |
| View | A screen |
| Receipt | Saved, already saved, or refused with a reason |
| AMEND | A correction that visibly supersedes |

The phase gives the most useful list for nothing: what is happening now is every interval begun and not ended.
{: #now data-kind="logic" data-name="What is happening now" data-from="verbs-and-phases-type-space"}

People and agents share one sentence, naming who, the verb and phase, the object, the amounts and how they are known, reached by tapping, typing, voice, or an agent's proposal that a person confirms, amends or refuses. The main risk is that 64 abstract verbs feel bureaucratic; profiles, labels and grants keep the surface in the user's own words.

### Open questions

#### How is an approval tied to exactly what it approved?
{: #how-is-an-approval-tied-to-exactly-what-it-approved data-state="open" data-from="approval" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Citing an address names a proposal precisely. Binding also its resource limits and the state it assumed needs a richer reference, and a rule for what happens when that state has moved.

#### How do independent organisations reconcile?
{: #how-do-independent-organisations-reconcile data-state="open" data-from="distinctions" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Separate logs need causal references, partial views, receipts, reservations and a way to hold conflicting claims. The single-log fold is a foundation within one scope.

#### How can people contest a record about them?
{: #how-can-people-contest-a-record-about-them data-state="open" data-from="distinctions" data-disposition="open" data-citation="draft: regrade against gen-spec-2, owner tap"}

Disagreement, correction, consent and access boundaries are named as part of usefulness. Corrections append and refer back, which preserves the disputed claim as well as the answer to it. How sensitive evidence is protected while remaining contestable is not settled.
