"""Semantic currency gate for a spec update.

Maps changed upstream paths to Design sections/tabs, lists open questions
and stale terms, and fails (nonzero) when a published section is not
reviewed_against the current bundle, a critical changed document is
unmapped, a question lacks a disposition, or a stale term is unmarked.
Owner waivers are explicit id=reason rows; silence never waives.
"""
import csv
import json
import re
import subprocess
from pathlib import Path

import example_vectors
import stale_terms

CRITICAL_PREFIXES = ("spec/", "design/gen-spec", "design/schema", "design/stream")
CLASSIFY = [
    ("spec", ("spec/",)), ("design", ("design/",)), ("register", ("register/", "design/register")),
    ("decisions", ("decisions", "docs/decisions")), ("findings", ("findings",)),
    ("pack", ("reference-pack", "packs/")), ("crates", ("crates/",)), ("docs", ("docs/",)),
]
DISPOSITIONS = {"open", "answered", "superseded"}


def classify(path):
    for name, prefixes in CLASSIFY:
        if any(path.startswith(p) or p in path for p in prefixes):
            return name
    return "other"


def changed_paths(upstream, from_rev, to_rev):
    out = subprocess.run(["git", "-C", str(upstream), "diff", "--name-only", f"{from_rev}..{to_rev}"],
                         capture_output=True, text=True)
    if out.returncode:
        raise ValueError(out.stderr.strip() or "git diff failed")
    return [line for line in out.stdout.splitlines() if line]


def extract_questions(text):
    questions, in_questions, lines = [], False, text.splitlines()
    for number, line in enumerate(lines):
        if line.startswith("### "):
            in_questions = line[4:].strip().lower() == "open questions"
        if in_questions and line.startswith("#### "):
            following = lines[number + 1] if number + 1 < len(lines) else ""
            attrs = dict(re.findall(r'data-([a-z-]+)="([^"]*)"', following))
            questions.append({"title": line[5:].strip(), "anchor": attrs.get("id") or _anchor(following),
                              "state": attrs.get("state", "open"),
                              "disposition": attrs.get("disposition"),
                              "citation": attrs.get("citation"), "from": attrs.get("from")})
    return questions


def _anchor(line):
    match = re.search(r"#([\w-]+)", line)
    return match.group(1) if match else None


def _covers(source, changed):
    return changed == source or changed.startswith(source.rstrip("/") + "/") or source.startswith(changed.rstrip("/") + "/")


LAB_DISPOSITIONS = {"publish", "historical", "link-only", "withhold"}
LAB_FORMAL_FIELDS = ("id", "title", "question", "author", "created", "kind", "base")


def build_labs_report(root, catalog_id, upstream, current, waivers=None):
    """Every upstream labs/* directory gets a row; undispositioned or
    Tier-A-unready labs fail the gate. Dispositions are draft owner-batch
    rows in _data/lab_dispositions.json; silence never waives."""
    root, upstream, waivers = Path(root), Path(upstream), waivers or {}
    disp_path = root / "_data" / "lab_dispositions.json"
    dispositions = json.loads(disp_path.read_text(encoding="utf-8")).get("labs", {}) if disp_path.exists() else {}
    sources = json.loads((root / "_data" / "sources.json").read_text(encoding="utf-8"))
    allowlisted = set(sources.get(catalog_id, {}).get("labs", []))
    status = {}
    status_path = upstream / "labs" / "status.csv"
    if status_path.exists():
        with status_path.open(encoding="utf-8") as fh:
            status = {r["lab"]: r.get("status") for r in csv.DictReader(fh)}
    rows, errors = [], []
    for lab_dir in sorted(p for p in (upstream / "labs").iterdir() if p.is_dir()):
        lab = lab_dir.name
        row = dispositions.get(lab, {})
        formal, formal_errors = False, []
        lab_json = lab_dir / "lab.json"
        if lab_json.exists():
            try:
                data = json.loads(lab_json.read_text(encoding="utf-8"))
                formal_errors = [f for f in LAB_FORMAL_FIELDS if not data.get(f)]
                base = (data.get("base") or {}).get("commit", "")
                if not re.fullmatch(r"[0-9a-f]{40}", base or ""):
                    formal_errors.append("base.commit-40hex")
                if data.get("id") != lab:
                    formal_errors.append("id!=folder")
                formal = not formal_errors
            except (ValueError, AttributeError) as exc:
                formal_errors = [str(exc)]
        html = len(list(lab_dir.rglob("*.html")))
        entry = {"id": lab, "tier": row.get("tier"), "disposition": row.get("disposition"),
                 "standing": row.get("standing"), "reviewed_against": row.get("reviewed_against"),
                 "allowlisted": lab in allowlisted, "formal": formal, "formal_errors": formal_errors,
                 "landing": any((lab_dir / n).exists() for n in ("README.md", "LANDING.md")),
                 "status": status.get(lab), "html_artifacts": html,
                 "owner_gate": row.get("owner_gate"), "reason": row.get("reason")}
        rows.append(entry)
        waived = f"lab:{lab}" in waivers
        if entry["disposition"] not in LAB_DISPOSITIONS and not waived:
            errors.append(f"lab {lab} lacks disposition publish/historical/link-only/withhold")
        if entry["allowlisted"] and entry["disposition"] not in ("publish", "historical") and not waived:
            errors.append(f"lab {lab} allowlisted but disposition {entry['disposition']}")
        if entry["tier"] in ("A", "A2") and not waived:
            if not formal:
                errors.append(f"lab {lab} Tier {entry['tier']} not formal lab.json ({', '.join(formal_errors) or 'missing'})")
            if entry["status"] in (None, "open"):
                errors.append(f"lab {lab} Tier {entry['tier']} status {entry['status'] or 'MISSING'} needs regrade")
            if entry["reviewed_against"] != current:
                errors.append(f"lab {lab} Tier {entry['tier']} not reviewed_against {current}")
    return rows, errors


def build_report(root, catalog_id, from_rev, to_rev, changed=None, waivers=None, upstream=None):
    root, waivers = Path(root), waivers or {}
    index = json.loads((root / "_data" / "design" / f"{catalog_id}.json").read_text(encoding="utf-8"))
    current = index["current"]
    bundle = next((v for v in index["versions"] if v["id"] == current), {"documents": []})
    critical_docs = [d["path"] for d in bundle["documents"] if d.get("role") == "critical"]
    changed = list(changed or [])
    sections, errors = [], []
    for section in index["sections"]:
        path = root / "_design" / catalog_id / f"{section['id']}.md"
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        questions = extract_questions(text)
        affected = [c for c in changed if any(_covers(s, c) for s in section.get("sources", []))]
        reviewed_against = section.get("reviewed_against")
        waived = section["id"] in waivers
        if section.get("published") and reviewed_against != current and not waived:
            errors.append(f"section {section['id']} not reviewed_against {current} (is {reviewed_against!r})")
        for question in questions:
            if question["disposition"] not in DISPOSITIONS and f"question:{question['anchor']}" not in waivers:
                errors.append(f"question {section['id']}#{question['anchor']} lacks disposition open/answered/superseded")
            if question["disposition"] in ("answered", "superseded") and not question["citation"]:
                errors.append(f"question {section['id']}#{question['anchor']} disposition needs citation")
        sections.append({**{k: section.get(k) for k in ("id", "title", "version", "state", "published", "reviewed", "commit")},
                         "reviewed_against": reviewed_against, "affected_by": affected,
                         "questions": questions, "waiver": waivers.get(section["id"])})
    mapped = {c for s in sections for c in s["affected_by"]}
    unmapped_critical = [c for c in changed if c not in mapped and classify(c) in ("spec", "pack", "decisions", "findings")
                         and c not in waivers]
    for path in unmapped_critical:
        errors.append(f"unmapped critical changed document {path}")
    lint_paths = [f"_design/{catalog_id}/{s['id']}.md" for s in sections]
    lint_paths += [f"standards/{catalog_id}/index.html", f"_data/handbook/{catalog_id}.json"]
    design_terms = [t for t in stale_terms.DEFAULT_TERMS if t['id'] in ('64-verbs', '64-acts', 'v01', 'version-1-kernel')]
    stale = stale_terms.scan_paths(root, lint_paths[:-2], terms=design_terms, waivers=waivers)
    stale += stale_terms.scan_paths(root, lint_paths[-2:], waivers=waivers)  # Start/Handbook: full specimen patterns; Design specimens need upstream markers (see hero-fix README)
    # Catalog is multi-product: lint only this catalog's entry block, so
    # another standard's v0.1 status is not a Stream stale term.
    catalog_path = root / "_data" / "catalog.yml"
    if catalog_path.is_file():
        block, inside = [], False
        for line in catalog_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip() == f"- id: {catalog_id}":
                inside = True
            elif inside and line.startswith("  - id:"):
                break
            if inside:
                block.append(line)
        stale += stale_terms.scan_text("\n".join(block), "_data/catalog.yml", waivers=waivers)
    for hit in stale:
        errors.append(f"stale term {hit['term']} at {hit['path']}:{hit['line']} disposition {hit['disposition']}")
    tabs = {tab: {"disposition": "review", "waiver": waivers.get(f"tab:{tab}")}
            for tab in ("Start", "Design", "Handbook", "Notes", "Code", "Specification", "Visuals", "Videos", "Labs", "Docs")}
    examples, example_errors = example_vectors.build_example_report(root, catalog_id, current, waivers)
    errors += example_errors
    labs = []
    if upstream:
        labs, lab_errors = build_labs_report(root, catalog_id, upstream, current, waivers)
        errors += lab_errors
    return {"catalog_id": catalog_id, "from": from_rev, "to": to_rev, "current": current,
            "critical_documents": critical_docs, "changed": [{"path": c, "class": classify(c)} for c in changed],
            "sections": sections, "tabs": tabs, "stale_terms": stale,
            "unmapped_critical": unmapped_critical, "waivers": waivers, "errors": errors, "labs": labs,
            "question_count": sum(len(s["questions"]) for s in sections), "examples": examples}


def render_markdown(report):
    lines = [f"# Spec-update coverage matrix · {report['catalog_id']} · {report['from']} → {report['to']}",
             "", f"Current bundle: `{report['current']}` · questions: {report['question_count']} · "
             f"gate: {'PASS' if not report['errors'] else 'FAIL'}", "",
             "## Tabs", "", "| Tab | Disposition | Waiver |", "|---|---|---|"]
    lines += [f"| {tab} | {row['disposition']} | {row['waiver'] or ''} |" for tab, row in report["tabs"].items()]
    lines += ["", "## Design sections", "",
              "| Section | Version | State | Reviewed against | Affected by | Questions | Disposition draft |",
              "|---|---|---|---|---|---|---|"]
    for s in report["sections"]:
        draft = "rewrite-to-current" if s["version"] != report["current"] else "review"
        lines.append(f"| {s['id']} | {s['version']} | {s['state']} | {s['reviewed_against']} | "
                     f"{', '.join(s['affected_by']) or '—'} | {len(s['questions'])} | {draft} |")
    lines += ["", "## Questions", "", "| Section | Question | Disposition | Citation |", "|---|---|---|---|"]
    for s in report["sections"]:
        for q in s["questions"]:
            lines.append(f"| {s['id']} | {q['title']} | {q['disposition'] or 'MISSING'} | {q['citation'] or ''} |")
    if report.get("labs"):
        lines += ["", "## Labs", "", "| Lab | Tier | Disposition | Allowlisted | Formal | Status | HTML | Reviewed against |",
                  "|---|---|---|---|---|---|---|---|"]
        for lab in report["labs"]:
            lines.append(f"| {lab['id']} | {lab['tier']} | {lab['disposition'] or 'MISSING'} | {lab['allowlisted']} | "
                         f"{lab['formal']} | {lab['status'] or 'MISSING'} | {lab['html_artifacts']} | {lab['reviewed_against']} |")
    ex = report.get("examples") or {}
    lines += ["", "## Examples / Start blocks / assets", "",
              f"- Start blocks: {', '.join(ex.get('blocks', [])) or '—'}",
              f"- Registered examples: {', '.join(ex.get('examples', [])) or '—'}",
              f"- Registered assets (OCR): {', '.join(ex.get('assets', [])) or 'none'}"]
    lines += ["", "## Changed paths", ""] + [f"- `{c['path']}` ({c['class']})" for c in report["changed"]]
    lines += ["", "## Stale terms", ""] + [f"- {h['path']}:{h['line']} {h['term']} → {h['disposition']}: {h['text']}"
                                           for h in report["stale_terms"]]
    lines += ["", "## Gate errors", ""] + [f"- {e}" for e in report["errors"]]
    lines += ["", "## Checklist", "",
              "- [ ] Owner version/state taps per section (batch)",
              "- [ ] Edit upstream design prose, never site copies",
              "- [ ] Start/catalog/Handbook sweep; stale lint clean or waived",
              "- [ ] sync --check, sync, tests/build/preview, 9-tab live verify",
              "- [ ] Record revision and waivers; attach this matrix to the PR"]
    return "\n".join(lines) + "\n"
