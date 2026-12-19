# Spec-update checklist

Run on every spec freeze. Piecemeal section fixes without the matrix fail.

1. Freeze revision recorded (spec SHA, pack manifest, main commit).
2. `scripts/babb-home spec-update <id> --from <old> --to <new> --upstream <checkout> --out matrix.md`
   — coverage matrix: tabs, Design sections, questions, changed paths, stale terms.
3. Owner version/state taps per section, batch; waivers as explicit `id=reason` rows.
4. Edit upstream design prose (never site copies); set `reviewed_against`,
   question `data-disposition`/`data-citation`, section sources include critical docs.
5. Start/catalog/Handbook sweep; stale-term lint clean or waived
   (rewrite / supersede / retain-historical labelled).
6. `sync --check`, `sync`, tests/build/preview, 9-tab live verify.
7. Record revision and waivers; attach completed matrix to the PR.
   Semantic gate must pass: no unreviewed published section, no unmapped
   critical document, no undispositioned question, no unmarked stale term.
