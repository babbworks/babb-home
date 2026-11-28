# Human-agent foundations, predictive work, and primitive review

Date: 2026-11-26. Status: discussion notes and proposed improvements, not approved changes. Captures the first human-agent architecture review and the owner's request to reconsider primitive dependencies before a scenario walkthrough.

## Primary observations

1. STREAM's strongest prospective contribution is durable, attributable work history across changing people, models, tools, sessions, and interpretations. Compactness supports this but does not alone provide it.
2. IN scopes work; IS records attributed claims; MAY bounds authority; TO accounts for directed quantities. Shared identities and history connect these functions.
3. Possible versus actual must preserve distinctions among proposal, approval, dispatch, receipt, observation, acceptance, and settlement. An accepted record is not automatically a true external-world claim.
4. Authority should be checked at consequential execution, against current scope and resource availability. Approval should bind the exact proposal and its constraints.
5. Concurrent agents require explicit ordering, causal references, atomic reservations where necessary, and conflict handling. Independently governed logs need cross-log receipts and reconciliation.
6. External effects need intent, dispatch, receipt, and unresolved-outcome records. Replaying state must never redispatch effects.
7. Agent context should be a task- and principal-specific view of a named history prefix with policy versions and supporting addresses. Model-generated summaries are attributed artifacts; determinism is not assumed.
8. Files need content identity, version relationships, provenance, availability, retention, and access policy. A digest alone does not ensure availability.
9. The evolving reader can support accountable institutional change: propose, check, affirm, activate. Example success, formal proof, and authorized governance decisions remain different evidence classes.
10. Evaluate cost per accepted outcome, including review, rework, and recovery. Keep unlike units separate until explicit valuation rules apply.

## Predicting work at any point

Distinguish three questions:

- Enabled actions: E(S,K,a) = {x | authorized(K,S,a,x) and preconditions(K,S,x)}.
- Reachable outcomes: iterate the transition relation from the named current state under declared assumptions and bounds.
- Likely outcomes: use an identified predictive model P(future | history, assumptions, model version). Logical admissibility alone supplies no probabilities.

Potential uses include remaining-work forecasts, resource shortages, blocked dependencies, handoff timing, budget exhaustion, alternatives, and the effect of withdrawing authority. Store forecast origin prefix, model, assumptions, horizon, uncertainty, and later outcomes. Preserve as-of forecasts; avoid using later evidence when evaluating them. Record external disturbances and model error rather than assuming a closed world.

## Suggested improvements for later consideration

Work lifecycle pack; execution-time authority; causality and federation; external-effect recovery; reproducible context and artifact contracts; selective access and human contestability. These are candidates for packs, policies, and adapters, not automatic additions to the kernel.

## Primitive review direction

Owner requests examining logical dependencies independently of current bootstrap ordering. Preserve existing design unless a simpler account improves executable semantics or clarity.

Candidate mathematical exploration: a typed transition system with states S, events e, guards G, and updates U. An event is enabled when G_e(S); its accepted result is U_e(S). This is a proposed unifying representation, not a derivation from Laws of Form.

- IN: membership predicate M_b(x,S), with interval-aware changes. Crossing changes membership; a boundary partitions a declared universe.
- IS: attributed claims about predicates or values. Negative evidence and absence of evidence must remain distinct.
- MAY: policy restricts the admissible transition relation by actor and scope. Identity/equality does not generate legitimate authority; root trust remains a declared premise.
- TO: paired updates of exact quantities, h' = h + q(e_j-e_i); conservation follows algebraically under compatible units. Resource transfer and information copying require distinct declared policies.

Investigate whether cross, call, combine, and re-enter can be typed operations over this representation. Complementing a predicate and executing a crossing are different operations. Sequential composition requires intermediate guards. Parallel composition requires conflict/commutation rules. Re-entry requires a declared recurrence and does not automatically yield four phases.

## Landscape PDF observations

Source: ~/Downloads/landscape - The Unfolding Tree.pdf, text extracted and pages 2-3 visually inspected.

The grid defines code = 64F + 32S + 16M + 8O + 2R + D. Its eight columns and sixteen rows give 128 coordinates. The document distinguishes cells from crossings between rows: sense, actuate, realise, anticipate, record, enact. These crossings are a promising focus for executable composition. For example, anticipate constructs a forecast linked to evidence; it cannot merely toggle a fact into a possibility. Realise requires evidence of outcome, not a bit flip.

The grid's current addresses differ from earlier sketches: OPEN 0x00, COMMIT 0x01, CREATE 0x02, AMEND 0x03, GRANT 0x0C, REVOKE 0x0D, BIND 0x06, ACK 0x0F. Preserve source/version identity before reconciling.

Semantic coordinates and ASCII transport must be distinguished: ASCII includes control codes and DEL, so a 128-position map is not automatically a printable, unescaped byte format. A finite algebra can support an unbounded domain vocabulary through typed operands and composition; fitting a table alone is not a universality proof.

## BitLedger/domain reconciliation

The owner's reference is to universal 14 pairs. The downloaded kernel summary section 7.2 lists 16 universal archetypes, and its later open question distinguishes original BitLedger's 14 financial pairs from ZAKO's financial pairs. Do not collapse these counts or assume the original source has been inspected.

The 16-row table mixes flow relationships, bundle patterns, corrections, seals, and continuation framing. Several flow predicates overlap: a parent-child transfer can also be internal and part of a distribution. Define multilabel classification or deterministic export precedence. Domain labeling must declare units, boundary, model, and any conversion rule. Unknown external endpoints should not be inferred to be physically outside every boundary merely because membership is absent.

## Sources for the preceding architecture review

- Local: 12-codeable-unfolding-kernel-plan.md; ../../overview/one-log.md; downloaded STREAM A Kernel That Unfolds From One Mark.md, section 7.
- https://www.anthropic.com/research/managed-agents (accessed 2026-11-26): session/harness/sandbox separation.
- https://a2a-protocol.org/latest/topics/life-of-a-task/ (accessed 2026-11-26): tasks, lifecycle, context, artifacts.
- https://scispace.com/papers/when-combinations-of-humans-and-ai-are-useful-a-systematic-4lucg0y0g23f (search abstract accessed 2026-11-26): evidence that collaboration quality depends on task and arrangement.

Next discussion: work from primitive signatures and dependency graph through candidate relations, coordinate classification, and domain refinements. Scenario walkthrough deferred at owner's request. No implementation or specification change approved.
