# STREAM foundations and sequential realization of logic

Prepared 2026-11-26 for the STREAM owner.

STREAM's emerging foundation is a small reader that can interpret, check, and activate definitions recorded in its history. Later relationships and operations become executable through constructions that earlier accepted definitions already make intelligible. Stable identities and explicit activation points preserve the meaning of that history as the reader's active vocabulary grows.

The owner identifies the recent analysis as a major advance toward the project's goals. This document preserves the technical observations and their implications. It distinguishes deductions within specified models from candidate design choices and questions still requiring proof or implementation. Recognition of the advance does not freeze the proposed language, authorize implementation, or establish universal completeness.

## 1 The objective and the change in approach

The objective is to obtain a compact, general recording system whose relationships have executable meaning. The 128-position matrix organizes relation, direction, modality, and context; typed operands and domain interpretations supply the breadth needed by organizations and engineering work.

The recent analysis temporarily sets aside the documented bootstrap order. It asks what must exist for each subsequent concept to become meaningful. This produces a dependency inquiry:

```text
construction
  -> occurrence identity
  -> structural relationships
  -> ordered change
  -> guarded composition
  -> reusable definitions
```

This is a candidate dependency structure, not a theorem that all of STREAM follows from one mark. The intended advance is to expose the small set of supplied mechanisms and derive as much as possible from their explicit behavior.

## 2 Three beginnings that must remain distinguishable

The formal beginning is an initial expression and permitted transformations. The machine beginning is the interpreter capable of representing and executing them. The organizational beginning is the trust and governance under which records and rule activations are accepted.

An empty expression, four empty containers, and a reader with minimal knowledge are different starting conditions. Four empty containers already supply structure and intended roles. An empty formal state still presupposes the calculus interpreting it.

A candidate formal beginning is the empty expression epsilon and an enclosure constructor. Finite expressions can be described by:

```text
E ::= empty | enclose(E) | beside(E,E)
```

Enclosure and juxtaposition are supplied constructors. They are not silently derived from the existence of a mark. Their equality, ordering, and occurrence rules must be specified.

## 3 Construction can carry relational meaning

The expressions `()`, `(())`, `()()`, and `(()())` exhibit occurrence, nesting, and adjacency. Nesting makes a containment relation inspectable in the representation itself.

If `parent(a) = b`, define strict containment by a nonempty path of parent links:

\[
\operatorname{in}(a,b)
\iff
\exists k\geq1:\operatorname{parent}^{k}(a)=b.
\]

For a finite rooted tree this relation is transitive and irreflexive. The representation supplies those laws. Acyclicity and unique parenthood must be preserved by later updates if the same laws are to continue holding.

This construction establishes tree containment. Multiple organizational memberships, shared artifacts, and overlapping scopes may require other relations or separately declared frames. It does not establish that every useful relationship is hierarchical.

**Observation:** a relation can be derived by inspecting construction, rather than supplied only as an indexed name.

## 4 Identity precedes naming

Two empty enclosures can have equal shape while remaining distinct occurrences:

\[
\operatorname{shape}(a)=\operatorname{shape}(b),\qquad a\neq b.
\]

Creation addresses offer stable occurrence references. Position in a containment tree is a location, which may change. A label is an attributed name, which may also change. Neither should silently replace occurrence identity.

Four comparisons must remain distinguishable: same occurrence, equal structure, equivalent meaning under rules, and continuing identity across changing states. The seed must state which comparisons it performs natively and which require recorded relationships.

## 5 Boundary relative change connects structure to plus and minus

Let membership of referent x in boundary B be m_B(x,S), with values zero or one. Comparing two ordered states produces four combinations:

| Before | After | Membership reading |
|---:|---:|---|
| 0 | 0 | Remains outside |
| 0 | 1 | Enters |
| 1 | 0 | Leaves |
| 1 | 1 | Remains inside |

Then:

\[
\delta_B(x,e)=m_B(x,S')-m_B(x,S).
\]

Entry gives +1, exit gives -1, and unchanged membership gives zero. The zero case does not distinguish remaining inside from remaining outside; the before/after pair retains that information.

For additive quantities, an event has an effect vector delta_e. If b selects the disjoint accounts within a boundary:

\[
\boxed{\Delta_B(e)=b^{\mathsf T}\delta_e}
\]

For a compatible-unit transfer from i to j:

\[
\delta_e=q(e_j-e_i),\qquad \mathbf1^{\mathsf T}\delta_e=0.
\]

The same event can be a loss to the sender, a gain to the recipient, and zero net change within a containing closed boundary. The event identity stays fixed while its evaluated effect depends on the selected frame.

**Deduction within this model:** containment and signed transfer reinforce one another mathematically. Boundary selection determines internal, incoming, and outgoing effects.

Membership change is not automatically resource transfer. Information copying, permissions, quantities, and claims have different effect laws. Increasing a liability is not automatically an economic benefit. Types and domain rules supply those distinctions.

## 6 Pairs contributes temporal and signed readings

The owner identifies the original symbolic reading as `>` future, `<` past, `+` gain, and `-` loss. This is a design-origin statement. The currently inspected Pairs implementation supplies a later operational language: `<` selects an operating expense from an asset; `>` an expense on credit; `<.>` an asset/liability relationship; and `..<` an asset-to-asset transfer. Typed endpoints determine posting direction.

The Pairs design reference specifies fourteen financial account pairs plus correction/netting and compound-continuation controls in a four-bit field. STREAM's later sixteen universal archetypes are a different classification requiring an explicit mapping. They must not be treated as the same table solely because both fit four bits.

The original plus/minus and past/future interpretation motivates two coordinates: effect orientation and temporal relation to a declared anchor. It does not by itself derive operating/non-operating distinctions, equity, or the full account taxonomy.

An actual present obligation can concern future settlement. Future time and hypothetical modality therefore remain distinct. A credit transaction may connect present recognition with a later discharge without making the present obligation merely speculative.

## 7 Predicates and assertions have different evidence

A predicate evaluates a condition over a declared state. An assertion records an attributed claim about a condition or value. The reader can inspect its own structural state directly; external-world claims depend on evidence and adopted policies.

No assertion, explicit denial, unknown result, and evaluation failure are different conditions. A partial reader cannot safely infer permission from failure to find a denial or other record.

Repeated evaluation over the same state can be idempotent while repeated assertions remain separate occurrences. A state effect and its audit history therefore need different identity rules.

## 8 Four relation families can share a state model

| Family | Candidate executable interpretation |
|---|---|
| IN | Membership and containment, with declared topology and temporal rules |
| IS | Typed attributed claims, definitions, and explicit supersession relationships |
| MAY | Restrictions on transitions by authenticated actor, grant, action, and scope |
| TO | Directed paired effects, including exact conserved transfers where the kind requires them |

An operation can be represented by a guard G and an update U:

\[
S\xrightarrow{e}S'\iff G_e(S)\land S'=U_e(S).
\]

Authorization and feasibility are distinct guard components. A balance may establish capacity to act; it does not establish legitimate permission. Initial authority remains a declared trust premise.

For sequential composition:

\[
U_{2\circ1}(S)=U_2(U_1(S)),
\]

\[
G_{2\circ1}(S)=G_1(S)\land G_2(U_1(S)).
\]

These equations describe sequential semantics. Atomic execution, intermediate visibility, failure handling, and external effects require additional contracts. A failed second step does not physically reverse an already performed external first step.

## 9 Cross call combine and reentry require typed interpretations

Complementing a predicate obeys `not(not(p)) = p`. Executing an entry twice need not undo the first entry. Arithmetic negation, membership reversal, retiring a claim, and compensating an external effect are distinct operations.

Calling can refer to evaluation, assertion, or ensuring a condition. Idempotence is appropriate for some state effects; it does not collapse distinct evidence occurrences.

Combination can mean product construction, conjunction, sequential composition, or compatible parallel effects. Each needs its own operand types and laws.

Reentry can be represented through a recurrence or recursive definition. Some recurrences stabilize, some oscillate, and some grow. Positive finite inference reaches a fixed point under the restrictions below. Reentry alone does not establish physical time or exactly four temporal phases.

**Design direction:** retain the intuitive connections while expressing the actual operations through explicit signatures and rules. The four historical names do not supply all of these semantics by themselves.

## 10 The reader and kernel can conduct a recorded dialogue

The proposed interaction is:

```text
propose -> check -> record outcome -> authorize activation -> activate
```

Later records invoke definitions established by earlier exchanges. The reader is the interpreter; the active kernel is its current interpretation environment. A separate talking process is not required.

Let H_n be history, K_n active definitions, B_n active base fact occurrences, and C_n the derived closure. A step computes an outcome and, when accepted, changes K or B. C is a reproducible projection.

Definition identity can exist before activation. A check can name the exact proposed definition. Activation names that definition and its effective position. Mutable labels do not determine the meaning of earlier calls.

The states of a definition are distinct: recorded, checked, authorized for activation, active, applicable to operands, and invoked. An applicable rule may derive a conclusion without executing an action.

## 11 Concepts can be latent without being native to the seed

A principal need not be a built-in entity category. A candidate rule is:

```text
principal(x) <- entity(x) and binding_verified(x,credential)
```

Before activation, this definition has no inferential effect. After activation, it can remain inapplicable until supporting facts arrive. Once those facts exist, the conclusion follows.

The protected process that establishes `binding_verified` must actually authenticate or rely on declared trusted evidence. The predicate name does not create authenticity. Being a principal does not itself confer a capability.

This distinction generalizes to roles, books, kinds, and operations. Their definitions may precede their applicable instances. A scheduler may subsequently request an action, but applicability alone does not trigger external effects.

## 12 Candidate seed language

The current concrete proposal uses eight expression forms:

| Form | Responsibility |
|---|---|
| relation | Propose typed base/derived predicate signatures and constraints |
| rule | Propose positive relational implications |
| action | Propose typed parameters, guards, approved write sets, and finite effects |
| activate | Admit an exact definition bundle under existing checks and governance |
| invoke | Request an active action through an authenticated envelope |
| fresh | Reserve a new occurrence reference inside an action |
| emit | Add a typed base fact occurrence inside an action |
| retire | Close a named live base occurrence while retaining its history |

Checks and receipts are mandatory interpreter behavior. They are not freely assertable success commands. Primitive types provisionally include references, bounded exact integers, bytes, booleans, and authenticated credential identities.

Eight surface forms are not eight elementary instructions. The reader still supplies parsing, reference resolution, matching, substitution, equality, evaluation, admission, staging, and commitment. Minimum trusted complexity remains an open comparison, not an achieved theorem.

## 13 Why finite inference can terminate

At a fixed finite history prefix, let D be the finite set of available values. Permit positive recursive rules with fixed predicate arities, but require variables to be bound by positive premises. Forbid fresh identities, generated integers, and new nested terms in inference rules.

There are at most:

\[
N=\sum_p |D|^{\operatorname{arity}(p)}
\]

possible ground tuples. Starting from active base tuples, each productive inference step adds a previously absent tuple. The process therefore reaches a fixed point after finitely many additions.

This proves termination under the stated restrictions, not efficient evaluation. Work limits need deterministic semantics; exceeding a limit cannot be treated as false. Proof explanations should use finite dependency structures rather than enumerate every recursive path.

Monotonic accumulation applies within one closure computation. Retiring a supporting fact or changing active definitions requires recomputation or correct dependency maintenance. Old derived conclusions cannot simply remain active forever.

## 14 Atomic effects and authority boundaries

Action guards use the completed pre-state. Effects are staged together and accepted only if type checks, approved write sets, and registered post-state constraints hold. A newly emitted grant cannot satisfy that same invocation's pre-state guard.

An action cannot directly write derived predicates such as `permitted`, or reserved metadata for activation and authentication. Possessing a fact reference does not authorize its retirement.

A refused action advances audit and retry tracking without changing domain state. Fresh references reserved by that attempt do not become live entities. Exact retries return the existing receipt; distinct submissions remain distinct attempts.

These rules assume serialized acceptance within a defined log scope. Cross-log authority, partial replicas, and distributed resource reservations need further contracts.

## 15 Eight concrete examples that anchor the proposal

1. An admitted creation action introduces distinct referents A, B, and root boundary R.
2. An attach action establishes parent(B,R) and parent(A,B), enforcing topology constraints.
3. Positive containment rules derive in(A,R) from those immediate edges.
4. A claim action emits an assertion whose author is taken from the authenticated caller, retaining occurrence identity.
5. A principal definition is recorded with an identity before activation.
6. Authorized activation makes it available at the next position; verified bindings later make it applicable.
7. A protected issue action creates a nondelegable one-use grant for an exact action version within boundary B.
8. A move action checks actor binding, the live grant, current parent occurrence, source and destination scope, and acyclicity. It atomically retires the old membership and grant occurrence and emits the new membership.

These are hand-worked design examples, not executed conformance results. They show how vocabulary, authority, and effects can be sequentially realized without hiding them in human-readable labels.

## 16 Interpretation and replay must follow the historical prefix

An activation at position n becomes effective for later positions. Admission of an earlier event uses the definitions and authority effective at that earlier position.

Final bootstrap review can add checks under completed knowledge, but later rules must not retroactively authorize earlier actions. This sharpens the earlier proposal to reread Segment 0 under completed rules: historical replay and additional retrospective checks have different meanings.

State replay never repeats external tool calls, payments, or physical actions. Those require intent, dispatch, receipt, and reconciliation records. An unresolved external outcome remains representable.

## 17 Relationship to the matrix roles and ASCII

The 128-position matrix can classify semantic coordinates while the expression language defines executable constructions. The eight seed forms are not the eight bootstrap acts, the four relations, or the six stored type bits.

A finite language can express a broad vocabulary through typed operands and composition. Coverage of all organizational verbs remains a modeling and conformance question. ASCII's 128 codes include control codes and DEL; a semantic coordinate map is distinct from a printable transport grammar.

The four fact roles have a candidate computational reading: operation interpretation, subject, counterpart, and typed parameter. Their sufficiency remains to be demonstrated for multiparty relationships, evidence, prior-claim references, and atomic bundles.

The matrix's row crossings are promising compound operations. Anticipation constructs a forecast linked to evidence and assumptions. Realization connects a prior possibility to an observed outcome. Neither is merely a modality-bit toggle. Sensing, actuation, recording, and enactment need equally explicit contracts.

## 18 Predictive work follows from the transition model

At any recorded prefix, STREAM could distinguish:

- enabled work: actions satisfying authority and preconditions;
- reachable outcomes: states obtainable by bounded exploration under declared assumptions;
- likely outcomes: forecasts from an identified predictive model and evidence.

The first two arise from executable logic. Probabilities and durations require additional models. A forecast should identify its origin prefix, assumptions, model version, horizon, and uncertainty so that subsequent outcomes can be compared without introducing later information into the original prediction.

## 19 Technical affirmations and remaining obligations

| Observation | Current standing |
|---|---|
| Tree containment laws can follow from construction | Deduction under a finite-tree representation and preserved constraints |
| Gain/loss can be boundary-relative evaluations of one event | Deduction for the specified membership or compatible additive model |
| Occurrence identity differs from structural equality | Necessary distinction for repeated equal records |
| Definitions can exist before activation and applicability | Concrete candidate representation and lifecycle |
| A reader can acquire executable vocabulary from prior definitions | Constructive design within the evaluator's fixed expressive power |
| Finite positive closure terminates | Argument under finite-domain and non-generating rule restrictions |
| Authorization and legitimate root trust arise from pure distinctions | Not established; root trust remains supplied |
| Four phases, four roles, or all 128 meanings are uniquely forced | Not established; explicit derivations or conventions still required |
| The proposed seed is the smallest possible | Not established; compare total trusted complexity of candidate machines |
| All Book invariants fit the current language | Incomplete; exact aggregation and conservation enforcement need specification |

Next work should identify every primitive dependency, compare positive recursion with bounded traversal, define complete-scope absence, and produce a canonical transcript of the eight examples. The expression grammar, integrity profile, and definition migration rules remain explicit design obligations.

## 20 Source and design provenance

The conceptual progression records the owner's STREAM design dialogue on 2026-11-26, including the return to primitive dependencies, Pairs' symbolic origin, and the kernel/reader dialogue. The detailed eight-form candidate is developed in the local working review note `15-candidate-seed-language-and-activation.md`; its essentials are included here so this synthesis stands alone.

Relevant local design sources are `12-codeable-unfolding-kernel-plan.md`, `14-human-agent-foundation-and-predictive-work.md`, and the downloaded *landscape - The Unfolding Tree* and *STREAM A Kernel That Unfolds From One Mark*. Pairs sources inspected were `entity-tool-design-ref.md`, `modules/link.py`, and `lib/entry.py` in the sibling Pairs repository.

The equations and seed proposal here are candidate STREAM constructions. No equivalence to the historical Laws of Form calculus, mathematical universality, performance result, or implementation conformance is asserted by this synthesis.
