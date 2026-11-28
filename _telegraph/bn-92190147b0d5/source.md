# Process log: finite seed model

Status: exploratory finite algebra and coordinate enumeration. No production code, kernel descriptor, or candidate semantics changed.

## 2026-11-27 03:34 UTC — question and files

Question carried forward: can the mark/boundary operations calculate the first relational distinctions and 128-position map, or do they organize distinctions whose meanings are supplied separately?

**Created:** [`seed-workbook.md`](seed-workbook.md) as a working ledger, and [`probes/finite_seed_enumerator.py`](probes/finite_seed_enumerator.py) as an executable finite model.

The model uses free syntax with constructors `M`, `X(x)`, `C(x)`, `P(x,y)`, and `R(x)`. Its only rewrite equations are `X(X(x)) = x` and `C(C(x)) = C(x)`. `P` and `R` remain opaque constructors because no equations were specified for them.

For the candidate 2×2 layer, the code uses term representatives `M` and `X(M)` for the direction coordinate, and `M` and `C(M)` for assertion. It forms products and crosses each product. It attaches the proposed English labels via a table rather than deriving those labels.

## 2026-11-27 03:36 UTC — run and observed result

**Command:**

```sh
python3 docs/creation/process/probes/finite_seed_enumerator.py
```

**Output:**

```text
rewrite checks: X(X(M))=M; C(C(M))=C(M)
combine and reenter remain opaque constructors under stated equations
operation-order check: crossing whole product != crossing one operand
operation-order check: C(X(M)) != X(C(M)); no equations settle either pair
finite-seed-enumerator: exploratory coordinate model
formal terms generated from M; semantic labels remain conventions
assertion representatives: M, C(M); direction representatives: M, X(M)
2 × 2 product, then cross each relation -> 8 unique normal forms
is       into positive -> in   / OPEN   term=P(M,M)
is       into crossed  -> in   / COMMIT term=X(P(M,M))
is       out  positive -> is   / CREATE term=P(M,X(M))
is       out  crossed  -> is   / AMEND  term=X(P(M,X(M)))
is not   into positive -> may  / GRANT  term=P(C(M),M)
is not   into crossed  -> may  / REVOKE term=X(P(C(M),M))
is not   out  positive -> to   / BIND   term=P(C(M),X(M))
is not   out  crossed  -> to   / ACK    term=X(P(C(M),X(M)))
seven stipulated binary axes -> 128 unique coordinates
four stipulated phases × 128 -> 512 unique coordinates
counts prove cardinality only; semantic derivation remains open
```

## What this run establishes

- The chosen free term syntax plus two equations can represent eight distinct normal forms for the chosen 2×2 product crossed by `X`.
- It checks the two equations on concrete terms and counts products from axes explicitly given to the program.
- The English names attached to `M`, `X(M)`, `C(M)`, each product, and each crossed product are a naming/interpretation table. They are not consequences of the rewrite equations.
- Operation-order results are unresolved because no distribution, commutation, or interaction equations were supplied. In this deliberately sparse algebra, both checked pairs remain distinct normal forms.
- Seven independent binary coordinates have 128 encodings, and four phases multiply that count to 512. Those are cardinality facts after the coordinates and phase range are supplied.

## What remains unestablished

This is not a complete generative calculus and not a proof of the proposed semantics. The carrier is a free syntax selected for the experiment; sorts are not typed; `combine` has no product laws; `reenter` has no dynamics; and there is no interpretation function into states or events. The term `M` is also being reused in two coordinate roles. That may be a deliberate shared origin, but the current equations do not explain why the roles differ by operand position.

Most importantly, `C(M)` is a syntactically distinct term and an idempotent fixed point under the chosen equation. The equation does not say it means negation. Likewise `X(M)` is a distinct term paired by an involution, but the equation does not give either member the meaning “into” or “out.”

## Concrete next step

Write a typed signature and interpretation contract: distinguish boundary, assertion, direction, product, and temporal sorts; state which constructors are permitted at each sort; then define what a term evaluates to and which observations distinguish the four relation operators. Once those are explicit, enumerate normal forms under all approved equations and generate counterexamples where competing interpretations collapse. Keep the 128-table map unfrozen until its axes have constructive derivations or are honestly listed as postulates.

The next reader-level code task remains replay conformance: missing/late/duplicate genesis, malformed-but-parseable entries, a valid genesis-to-fact trace, and refusal preserving semantic state. It is a separate implementation obligation from this algebra experiment.
