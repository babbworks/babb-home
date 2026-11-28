# Candidate input for future web interface design guidance

**Status:** owner-supplied mathematical model and interface-design input, 2026-11-26. Preserve as a candidate source for a future Web Interface Guidance document. This is not yet a ratified mathematical specification or a replacement for the existing interface mock-up.

## Design intent

Make the generative process itself inspectable. The interface should show how a minimal set of primitives and operations is proposed to unfold into relations, acts, context, phase, and system behavior. It should let a reader distinguish what is claimed as mathematically forced, what depends on an interpretive commitment, and what remains a testable convention.

The central visual idea is a finite tree or staged derivation. Each operation acts on distinctions already available; the result becomes a later operand. The interface should present the derivation and its confidence, not only the final 64 or 128-position grid.

## Source model to carry forward

### Primitives

- `B` — boundary/distinction; marked and unmarked sides.
- `N` — next/succession; order, address, quantity, or clock tick.
- `S` — same/equality; identity versus difference.

### Operations

- `cross(x)`: invert side; `cross(cross(x)) = x`.
- `call(x)`: assert which side is occupied; `call(call(x)) = call(x)`.
- `combine(x,y)`: take the Cartesian product of distinctions.
- `reenter(x)`: apply a distinction to a space that contains it; the source proposes oscillation/time.

### Proposed unfolding and confidence grades

| Step | Operation and operand | Proposed result | Count | Source grade |
|---|---|---|---:|---|
| 1 | Given: nothing | Mark `M` | 2 | FORCED |
| 2 | `cross(M)` | Direction: into/out of | 2 | FORCED |
| 3 | `call(M)` | Assertion: is/is not | 2 | FORCED |
| 4 | `combine(direction, assertion)` | `in`, `is`, `may`, `to` | 4 | FORCED |
| 5 | `cross` each relation | Eight directional acts | 8 | IMPLIED |
| 6 | `call` an act | Fact/possible | 16 | STRONG |
| 7 | `reenter` the log boundary | Frame/world | 32 | STRONG |
| 8 | `call` what crosses | Sign/substance | 64 | STRONG |
| 9 | `call ∘ S` on subject/object | Self/other | 128 | SOFT |
| 10 | `reenter(N)` applied to time | Instant/begin/end/sample | ×4 | FORCED |

The proposed mapping of the four relations is:

```text
in  = is     × into
is  = is     × out of
may = is not × into
to  = is not × out of
```

The directional acts are proposed as:

```text
in+  OPEN       in−  COMMIT
is+  CREATE     is−  AMEND
may+ GRANT      may− REVOKE
to+  BIND       to−  ACK
```

The source model says the stored coordinates are relation (2 bits), direction (1), fact/possible (1), and phase (2); frame/world, sign/substance, and self/other are derived from kinds and roles. It proposes four roles: subject, object, kind, and measure. It also assigns behaviors to the four relation families: containment for `in`, superseding valuation for `is`, scoped authority for `may`, and conserved directed quantity for `to`.

The source explicitly places those container behaviors in an interpretive layer rather than claiming they follow from the generative operations. Step 9 is the least settled and is tied to a proposed derivability check over a 75-entry corpus.

## Interface guidance implied by this model

1. **Show derivation as a path, not just a code grid.** Let a user move from the primitive mark through each operation to a relation or type. Each node should expose the operation, operand(s), output distinction, count, and where the result is reused.
2. **Make certainty visible at every step.** Preserve the source grades `FORCED`, `STRONG`, `SOFT`, and `IMPLIED` as distinct labels with text or shape as well as color. Provide a short explanation of what assumption or test would change the grade.
3. **Separate generation from interpretation.** Visually distinguish the combinatorial product (for example two binary axes produce four cells) from the assignment of those cells to STREAM meanings, and distinguish both from the behaviors of the four state projections.
4. **Expose stored versus derived information.** For a selected fact, show the six directly encoded bits, the proposed three derived context bits, the source roles/kind used to derive them, and whether the result is unique, ambiguous, or invalid.
5. **Let users inspect the operation semantics.** Selecting `in`, `is`, `may`, or `to` should reveal its role signature, direction interpretation, state effect, relevant invariant, and one concrete example.
6. **Keep phase separate from modality and evidence.** Show instant/begin/end/sample as temporal form; fact/possible as occurrence modality; measured/estimated/asserted/disputed as evidence status. Do not use one icon or control to imply all three.
7. **Show open questions as first-class UI state.** Step 9 and any failed or unrun derivability checks should appear as unresolved, not be hidden behind a polished label. Link each open node to its corpus cases or proof obligation.
8. **Make the model explorable at multiple scales.** Provide a compact overview, a step-by-step derivation view, and a fact-level inspector showing glyphs, roles, context derivation, and resulting projection changes.
9. **Keep presentation labels replaceable.** Show canonical coordinates and semantic signatures alongside local words. A translation or synonym should alter presentation while the selected pack/version remains inspectable.
10. **Explain state effects as before/after changes.** When a fact is selected, show which projections would change and which invariants are checked; distinguish a proposed operation from an accepted transition.

## Guardrails for using this source

- Treat the table's grades as the source author's current grading, not as proofs supplied by the interface.
- Do not present “two binary distinctions imply these four STREAM meanings” as a theorem without exposing the semantic mapping step.
- Do not imply the four container laws are consequences of the tree; display them as declared relation semantics.
- Do not claim the six-bit layout is validated until the context-derivability test and round-trip checks are reported separately.
- Distinguish the conceptual 128-position map from the actual encoded glyphs, ASCII bytes, and any hardware representation.
- Keep this input separate from the current 64-act interface mock-up until the derivation and type layout are reconciled with the chosen kernel version.

## Intended later use

When writing the eventual Web Interface Design Guidance, use this note as a source for the **Unfolding/Derivation Explorer**: a UI that teaches the model by letting people inspect each generative step, its certainty, its encoded form, its interpretation, and its operational effect. The existing screens for Now, Act, Books, Things, and Attention can remain the operational surface; the derivation explorer would explain the model behind them.
