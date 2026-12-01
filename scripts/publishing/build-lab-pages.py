#!/usr/bin/env python3
"""Build one site page per formal STREAM Lab, from the Stream repository.

Run it with `scripts/babb-home sync stream`. The Lab ids to publish are listed
under "labs" in the stream entry of `_data/sources.json`; the generator reads
each Lab folder in the Stream checkout and writes its page under
`standards/stream/labs/<lab-id>/`, with the Lab's artifacts copied verbatim
beside it, plus a catalogue (`_data/stream_labs.json`) the Labs tab reads.

This is the workspace-side Lab-page generator (stdlib only, deterministic,
read-only w.r.t. the Lab folder, re-runnable: new materials land in the Lab,
run the sync again, the page updates in place), vendored here as the
publishing home the Lab-page routine proposed. It never writes into the
Stream checkout. Formal Labs stay distinct from the interactive labs in the
visuals catalogue: those are prototypes, these are Lab records.
"""

import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources  # noqa: E402

VERSION = "1.1.0"
REQUIRED_LAB_JSON = ("id", "title", "question", "author", "created", "kind", "base")


class LabPageError(Exception):
    """Input error: fail loudly, do not emit a partial page."""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise LabPageError(f"cannot read {path}: {e}")


def load_lab(lab_dir: Path) -> dict:
    lab_dir = lab_dir.resolve()
    if not lab_dir.is_dir():
        raise LabPageError(f"not a directory: {lab_dir}")
    lab_json = lab_dir / "lab.json"
    if not lab_json.is_file():
        raise LabPageError(f"missing lab.json in {lab_dir} — not a Lab folder")
    try:
        data = json.loads(read_text(lab_json))
    except json.JSONDecodeError as e:
        raise LabPageError(f"lab.json in {lab_dir} is not valid JSON: {e}")
    if not isinstance(data, dict):
        raise LabPageError(f"lab.json in {lab_dir} is not an object")
    for field in REQUIRED_LAB_JSON:
        if field not in data:
            raise LabPageError(f"lab.json in {lab_dir} is missing field {field!r}")
    base = data.get("base") or {}
    commit = base.get("commit", "")
    if not re.fullmatch(r"[0-9a-f]{40}", commit or ""):
        raise LabPageError(
            f"lab.json in {lab_dir}: base.commit is not a full 40-hex commit: {commit!r}"
        )
    if data["id"] != lab_dir.name:
        raise LabPageError(
            f"lab.json id {data['id']!r} does not match folder name {lab_dir.name!r}"
        )
    return data


def load_status(lab_dir: Path, lab_id: str) -> dict:
    """Latest status.csv row for this lab.

    Prefers a status.csv inside the Lab folder; falls back to the
    repository-level labs/status.csv next to the Lab folder, which is where
    `record.py lab status` records rows.
    """
    status_csv = lab_dir / "status.csv"
    if not status_csv.is_file():
        status_csv = lab_dir.parent / "status.csv"
    if not status_csv.is_file():
        return {"status": "open", "by": "—", "date": "—", "learned": "No status row in this package."}
    try:
        rows = list(csv.DictReader(read_text(status_csv).splitlines()))
    except csv.Error as e:
        raise LabPageError(f"cannot parse {status_csv}: {e}")
    mine = [r for r in rows if r.get("lab") == lab_id]
    if not mine:
        return {"status": "open", "by": "—", "date": "—", "learned": "No status row for this lab."}
    row = mine[-1]
    return {
        "status": row.get("status", "open"),
        "by": row.get("by", "—"),
        "date": row.get("date", "—"),
        "learned": row.get("learned", ""),
    }


# ---------------------------------------------------------------- markdown

def _inline(text: str) -> str:
    """Inline markdown: code, bold, italic, links. Input is escaped first.

    Code spans are split out before bold/italic run, so a ``*`` inside
    `code` can never open an emphasis tag (that produced unbalanced
    markup in prep-02, found 2026-12-01).
    """
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) >= 2:
            out.append("<code>" + html.escape(part[1:-1]) + "</code>")
            continue
        seg = html.escape(part)
        seg = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", seg)
        seg = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", seg)
        seg = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', seg)
        out.append(seg)
    return "".join(out)


def _is_table_sep(line: str) -> bool:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def md_to_html(md: str) -> str:
    """Small deterministic Markdown converter (see module docstring)."""
    lines = md.splitlines()
    out = []
    i = 0
    in_code = False
    code_buf = []

    def flush_para(buf):
        if buf:
            out.append("<p>" + " ".join(_inline(x) for x in buf) + "</p>")
            buf.clear()

    para = []
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush_para(para)
            if not in_code:
                in_code = True
                code_buf = []
            else:
                in_code = False
                out.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue
        stripped = line.strip()
        if not stripped:
            flush_para(para)
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            flush_para(para)
            out.append(f"<h{len(m.group(1)) + 1}>{_inline(m.group(2))}</h{len(m.group(1)) + 1}>")
            i += 1
            continue
        if stripped == "---":
            flush_para(para)
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith("> "):
            flush_para(para)
            out.append("<blockquote><p>" + _inline(stripped[2:]) + "</p></blockquote>")
            i += 1
            continue
        # table: header row followed by separator row
        if "|" in line and i + 1 < len(lines) and _is_table_sep(lines[i + 1]):
            flush_para(para)
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            out.append("<table><thead><tr>" + "".join(
                f"<th>{_inline(c)}</th>" for c in header) + "</tr></thead><tbody>")
            i += 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                out.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in cells) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue
        if re.match(r"^(\s*[-*]|\s*\d+[.)])\s+", line):
            flush_para(para)
            items = []
            while i < len(lines) and re.match(r"^(\s*[-*]|\s*\d+[.)])\s+", lines[i]):
                items.append(re.sub(r"^(\s*[-*]|\s*\d+[.)])\s+", "", lines[i]))
                i += 1
            out.append("<ul>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + "</ul>")
            continue
        para.append(stripped)
        i += 1
    if in_code:
        raise LabPageError("unterminated fenced code block in markdown input")
    flush_para(para)
    return "\n".join(out)


def first_line_summary(md: str) -> str:
    for line in md.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("```"):
            continue
        return re.sub(r"[#*_`\[\]()]", "", s)[:160]
    return "(empty note)"


# ---------------------------------------------------------------- inventory

def inventory(root: Path, rel_base: str = "") -> list:
    """Sorted list of (relative path, size, sha256) for all files under root."""
    rows = []
    for p in sorted(root.rglob("*")):
        if p.is_file():
            rows.append((str(p.relative_to(root)), p.stat().st_size, sha256_file(p)))
    return rows


def file_table(rows, caption) -> str:
    if not rows:
        return f"<p><em>{html.escape(caption)}: none.</em></p>"
    body = "".join(
        f"<tr><td><code>{html.escape(path)}</code></td>"
        f"<td class=\"num\">{size:,}</td>"
        f"<td><code>{h[:12]}…</code></td></tr>"
        for path, size, h in rows
    )
    return (
        f"<table><thead><tr><th>File</th><th>Size (B)</th>"
        f"<th>SHA-256 (first 12)</th></tr></thead><tbody>{body}</tbody></table>"
    )


def evidence_runs(lab_dir: Path) -> list:
    runs_file = lab_dir / "evidence" / "runs.jsonl"
    if not runs_file.is_file():
        return []
    runs = []
    for line in read_text(runs_file).splitlines():
        if not line.strip():
            continue
        try:
            runs.append(json.loads(line))
        except json.JSONDecodeError as e:
            raise LabPageError(f"bad JSON line in {runs_file}: {e}")
    return runs

# ---------------------------------------------------------------- page build

CSS = """
body{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;line-height:1.55;
max-width:880px;margin:0 auto;padding:24px 16px;color:#1c1917;background:#faf7f2}
@media (prefers-color-scheme: dark){body{color:#e7e0d6;background:#1c1917}
a{color:#f0b429}code,pre{background:#2a2521}table,th,td{border-color:#4a4238}}
h1{font-size:1.7em;line-height:1.25}h2{border-top:2px solid #b45309;
padding-top:12px;margin-top:36px}h3{margin-top:24px}
a{color:#9a3412}code,pre{background:#efe9df;padding:1px 4px;border-radius:3px}
pre{overflow-x:auto;padding:12px}pre code{background:none;padding:0}
table{border-collapse:collapse;width:100%;margin:12px 0}
.tscroll{overflow-x:auto;max-width:100%}
p,li,td,a{overflow-wrap:break-word}
a,code{overflow-wrap:anywhere}
th,td{border:1px solid #d6cfc2;padding:6px 8px;text-align:left;vertical-align:top}
th{background:#efe9df}td.num{text-align:right;font-variant-numeric:tabular-nums}
.banner{border:2px solid #b45309;border-radius:8px;padding:12px 16px;
background:#fff7ed;margin:16px 0}
@media (prefers-color-scheme: dark){.banner{background:#2a2118}}
.banner p{margin:4px 0}.status-open{color:#166534;font-weight:700}
.status-accepted{color:#166534;font-weight:700}
.status-rejected,.status-withdrawn,.status-superseded{color:#991b1b;font-weight:700}
.status-deferred{color:#92400e;font-weight:700}
details{border:1px solid #d6cfc2;border-radius:6px;padding:8px 12px;margin:10px 0}
summary{cursor:pointer;font-weight:600}
.meta{color:#57534e;font-size:.92em}
@media (prefers-color-scheme: dark){.meta{color:#a8a29e}}
footer{margin-top:48px;border-top:1px solid #d6cfc2;padding-top:12px}
"""

SECTION_ORDER = ("header", "question", "readme", "files", "artifacts",
                 "evidence", "notes", "engages", "decisions", "data")


def build_page(lab_dir: Path, out_dir: Path = None, artifacts_base: Path = None) -> str:
    lab = load_lab(lab_dir)
    lab_id = lab["id"]
    status = load_status(lab_dir, lab_id)
    rel = lambda p: str(Path(p).relative_to(lab_dir.resolve()))
    def artifact_href(path):
        """Link from the generated page to an artifact file, relative to the page's home."""
        import os
        if artifacts_base is not None:
            target = artifacts_base.resolve() / path
        else:
            target = lab_dir.resolve() / "artifacts" / path
        base = out_dir.resolve() if out_dir is not None else Path("generated-lab-pages").resolve()
        return os.path.relpath(target, base)

    def section(title, body):
        return f"<h2>{html.escape(title)}</h2>\n{body}"

    parts = []
    parts.append("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
                 "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
                 f"<title>{html.escape(lab['title'])} — Lab {html.escape(lab_id)}</title>\n"
                 f"<style>{CSS}</style>\n</head>\n<body>")
    parts.append(f"<h1>{html.escape(lab['title'])}</h1>")
    parts.append(f"<p class=\"meta\">Lab <code>{html.escape(lab_id)}</code> · "
                 f"{html.escape(lab['created'])} · author "
                 f"{html.escape(lab['author'])} · kind "
                 f"{html.escape(lab['kind'])}</p>")
    status_cls = "status-" + re.sub(r"[^a-z]", "", status["status"].lower())
    parts.append(
        "<div class=\"banner\" role=\"status\">"
        f"<p>Status: <span class=\"{status_cls}\">{html.escape(status['status'])}</span>"
        f" · by {html.escape(status['by'])} · {html.escape(status['date'])}</p>"
        + (f"<p>{html.escape(status['learned'])}</p>" if status["learned"] else "")
        + "</div>")

    # question
    parts.append(section("Question", f"<p>{html.escape(lab['question'])}</p>"))

    # README (the readable account)
    readme = lab_dir / "README.md"
    if readme.is_file():
        parts.append(section("What was done, what was learned", md_to_html(read_text(readme))))
    else:
        parts.append(section("What was done, what was learned",
                             "<p><em>No README.md in this Lab.</em></p>"))

    # files/ (+ files.csv when published)
    files_dir = lab_dir / "files"
    files_csv = lab_dir / "files.csv"
    if files_csv.is_file():
        try:
            rows = list(csv.DictReader(read_text(files_csv).splitlines()))
        except csv.Error as e:
            raise LabPageError(f"cannot parse {files_csv}: {e}")
        body = "<table><thead><tr><th>Path</th><th>Change</th><th>Hash</th>"
        body += "<th>Base hash</th></tr></thead><tbody>"
        for r in rows:
            body += ("<tr><td><code>" + html.escape(r.get("path", "")) + "</code></td><td>"
                     + html.escape(r.get("change", "")) + "</td><td><code>"
                     + html.escape((r.get("hash", "") or "")[:12]) + "…</code></td><td><code>"
                     + html.escape((r.get("base_hash", "") or "")[:12]) + "…</code></td></tr>")
        body += "</tbody></table>"
        parts.append(section("Files changed (published files.csv)", body))
    else:
        rows = inventory(files_dir) if files_dir.is_dir() else []
        rows = [r for r in rows if not r[0].endswith(".gitkeep")]
        parts.append(section("Files changed (working files/)",
                             file_table(rows, "No changed files recorded yet")
                             + "<p class=\"meta\">.gitkeep is never counted as Lab content. "
                               "A published Lab lists files.csv here instead.</p>"))

    # artifacts
    art_dir = lab_dir / "artifacts"
    if art_dir.is_dir():
        rows = inventory(art_dir)
        if rows:
            items = []
            for path, size, h in rows:
                items.append(
                    f"<tr><td><a href=\"{html.escape(artifact_href(path))}\">"
                    f"<code>{html.escape(path)}</code></a></td>"
                    f"<td class=\"num\">{size:,}</td><td><code>{h[:12]}…</code></td></tr>")
            body = ("<table><thead><tr><th>Artifact</th><th>Size (B)</th>"
                    "<th>SHA-256 (first 12)</th></tr></thead><tbody>"
                    + "".join(items) + "</tbody></table>"
                    + "<p class=\"meta\">Artifacts are linked to the Lab folder, not "
                      "embedded: embedding them would make this page unreadable. "
                      "Links are relative to the generated page's home.</p>")
        else:
            body = "<p><em>No artifacts.</em></p>"
        parts.append(section("Artifacts", body))
    else:
        parts.append(section("Artifacts", "<p><em>No artifacts directory.</em></p>"))

    # evidence
    ev_dir = lab_dir / "evidence"
    ev_body = ""
    runs = evidence_runs(lab_dir)
    if runs:
        rows = "".join(
            f"<tr><td><code>{html.escape(str(r.get('id', '')))}</code></td>"
            f"<td>{html.escape(str(r.get('time', '')))}</td>"
            f"<td><code>{html.escape(str(r.get('command', '')))}</code></td>"
            f"<td class=\"num\">{html.escape(str(r.get('exit_code', '')))}</td></tr>"
            for r in runs)
        ev_body += ("<h3>Recorded runs</h3><table><thead><tr><th>Run</th><th>Time (UTC)</th>"
                    "<th>Command</th><th>Exit</th></tr></thead><tbody>"
                    + rows + "</tbody></table>")
    else:
        ev_body += "<p><em>No recorded runs in evidence/runs.jsonl yet.</em></p>"
    if ev_dir.is_dir():
        rows = inventory(ev_dir)
        rows = [r for r in rows if r[0] != "runs.jsonl"]
        ev_body += "<h3>Evidence files</h3>" + file_table(rows, "No evidence files")
    parts.append(section("Evidence", ev_body))

    # notes (dated additions, chronological; filename order is date order)
    # The decisions note is excluded here: it has its own Decisions
    # section below (audit 2026-12-01 caught it rendered twice).
    notes_dir = lab_dir / "notes"
    note_files = sorted(notes_dir.glob("*.md")) if notes_dir.is_dir() else []
    note_files = [n for n in note_files if "decisions-from-chat" not in n.name]
    if note_files:
        blocks = []
        for nf in note_files:
            text = read_text(nf)
            summary = first_line_summary(text)
            blocks.append(
                f"<details><summary><code>{html.escape(nf.name)}</code> — "
                f"{html.escape(summary)}</summary>\n{md_to_html(text)}</details>")
        parts.append(section("Notes (later additions)", "\n".join(blocks)))
    else:
        parts.append(section("Notes (later additions)", "<p><em>No notes.</em></p>"))

    # engages
    engages = lab.get("engages") or []
    if engages:
        rows = "".join(
            f"<tr><td><code>{html.escape(str(e.get('ref', '')))}</code></td>"
            f"<td>{html.escape(str(e.get('how', '')))}</td></tr>"
            for e in engages)
        parts.append(section("Engages",
                             "<table><thead><tr><th>Reference</th><th>How</th></tr></thead><tbody>"
                             + rows + "</tbody></table>"))
    else:
        parts.append(section("Engages",
                             "<p><em>No engages recorded in lab.json yet. "
                             "Engages are added through <code>record.py lab engage</code>.</em></p>"))

    # decisions (from the decisions note, if present)
    dec = sorted((lab_dir / "notes").glob("*decisions-from-chat*.md")) \
        if (lab_dir / "notes").is_dir() else []
    if dec:
        dec_text = read_text(dec[0])
        # Drop the note's own top heading: the section already carries it
        # (rendered as a doubled "Decisions from chat" heading otherwise).
        dec_lines = dec_text.splitlines()
        if dec_lines and dec_lines[0].startswith("# "):
            dec_text = "\n".join(dec_lines[1:])
        parts.append(section("Decisions from chat",
                             "<p class=\"meta\">Recorded from the chat record; no "
                             "transcripts are filed in a Lab. "
                             f"Source: <code>notes/{html.escape(dec[0].name)}</code>.</p>"
                             + md_to_html(dec_text)))
    else:
        parts.append(section("Decisions from chat",
                             "<p><em>No decisions note filed yet.</em></p>"))

    # data (lab-ready packages only; not part of the spec folder shape)
    data_dir = lab_dir / "data"
    if data_dir.is_dir():
        rows = inventory(data_dir)
        body = file_table(rows, "No data files")
        csvs = [r for r in rows if r[0].endswith(".csv")]
        for path, _, _ in csvs:
            try:
                with open(data_dir / path, newline="", encoding="utf-8") as f:
                    rdr = list(csv.reader(f))
                widths = {len(r) for r in rdr}
                body += (f"<p>CSV check <code>{html.escape(path)}</code>: "
                         f"{len(rdr)} rows, column counts {sorted(widths)}.</p>")
            except (OSError, csv.Error) as e:
                raise LabPageError(f"cannot check CSV {data_dir / path}: {e}")
        parts.append(section("Data", body))

    parts.append(
        "<footer><p class=\"meta\">Generated by generate_lab_page.py v" + VERSION
        + " from the Lab folder alone. This page never edits the Lab. "
        "Base commit <code>" + html.escape(lab["base"]["commit"]) + "</code>"
        + (" (from " + html.escape(str(lab["base"].get("from"))) + ")"
           if lab["base"].get("from") else " (base chosen directly)")
        + ". Status is the latest row in status.csv at generation time.</p></footer>")
    parts.append("</body>\n</html>\n")
    html_out = "".join(parts)
    # Every table scrolls in place instead of widening the page (audit
    # 2026-12-01: mobile 390px overflow from wide tables).
    html_out = html_out.replace("<table>", "<div class=\"tscroll\"><table>")
    html_out = html_out.replace("</table>", "</table></div>")
    return html_out


def build_index(pages: list, out_dir: Path) -> str:
    rows = "".join(
        f"<tr><td><a href=\"{html.escape(p['file'])}\"><code>{html.escape(p['id'])}</code></a></td>"
        f"<td>{html.escape(p['title'])}</td>"
        f"<td>{html.escape(p['question'])}</td>"
        f"<td>{html.escape(p['status'])}</td>"
        f"<td><code>{html.escape(p['base'][:12])}…</code></td></tr>"
        for p in pages)
    return ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            "<title>STREAM Labs</title>\n<style>" + CSS + "</style>\n</head>\n<body>"
            "<h1>STREAM Labs</h1>"
            "<p class=\"meta\">One page per Lab, auto-organized from the Lab folder. "
            "Generated by generate_lab_page.py v" + VERSION + ".</p>"
            "<div class=\"tscroll\"><table><thead><tr><th>Lab</th><th>Title</th><th>Question</th>"
            "<th>Status</th><th>Base</th></tr></thead><tbody>" + rows + "</tbody></table></div>"
            "</body>\n</html>\n")


def main(argv) -> int:
    out_dir = Path("generated-lab-pages")
    labs_dir = None
    artifacts_base = None
    page_name = None
    lab_dirs = []
    i = 0
    while i < len(argv):
        if argv[i] == "--out-dir" and i + 1 < len(argv):
            out_dir = Path(argv[i + 1])
            i += 2
        elif argv[i] == "--labs-dir" and i + 1 < len(argv):
            labs_dir = Path(argv[i + 1])
            i += 2
        elif argv[i] == "--artifacts-base" and i + 1 < len(argv):
            artifacts_base = Path(argv[i + 1])
            i += 2
        elif argv[i] == "--page-name" and i + 1 < len(argv):
            page_name = argv[i + 1]
            i += 2
        elif argv[i].startswith("--"):
            print(f"error: unknown option {argv[i]}", file=sys.stderr)
            return 2
        else:
            lab_dirs.append(Path(argv[i]))
            i += 1
    if labs_dir is not None:
        if not labs_dir.is_dir():
            print(f"error: --labs-dir is not a directory: {labs_dir}", file=sys.stderr)
            return 2
        lab_dirs += sorted(p for p in labs_dir.iterdir()
                           if p.is_dir() and (p / "lab.json").is_file())
    if not lab_dirs:
        print("usage: generate_lab_page.py <lab-dir> [...] [--out-dir DIR] "
              "or: generate_lab_page.py --labs-dir DIR [--out-dir DIR]", file=sys.stderr)
        return 2
    seen = set()
    pages = []
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        for lab_dir in lab_dirs:
            lab = load_lab(lab_dir)
            if lab["id"] in seen:
                raise LabPageError(f"duplicate lab id on the command line: {lab['id']}")
            seen.add(lab["id"])
            page = build_page(lab_dir, out_dir, artifacts_base)
            out_file = out_dir / (page_name or f"{lab['id']}.html")
            out_file.write_text(page, encoding="utf-8")
            status = load_status(lab_dir, lab["id"])
            pages.append({"id": lab["id"], "title": lab["title"],
                          "question": lab["question"], "status": status["status"],
                          "base": lab["base"]["commit"], "file": out_file.name})
            print(f"wrote {out_file} ({len(page):,} bytes)")
        (out_dir / "index.html").write_text(build_index(pages, out_dir), encoding="utf-8")
        print(f"wrote {out_dir / 'index.html'}")
    except LabPageError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))


# ------------------------------------------------------------------- builder

def _emit(path, data, written, root):
    """Write `data` at `path`, recording the path relative to `root`."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
    written.append(path.relative_to(root))


def build_labs(stream, root, source_entry):
    """(written paths, catalogue rows) for every Lab listed in the config."""
    stream, root = Path(stream).resolve(), Path(root)
    written, rows = [], []
    for lab_id in source_entry.get("labs", []):
        try:
            lab_dir = sources.source_file(stream, f"labs/{lab_id}")
            lab = load_lab(lab_dir)
            status = load_status(lab_dir, lab_id)
        except (LabPageError, sources.Refused) as error:
            raise sources.Refused(f"lab {lab_id}: {error}")
        if lab["id"] != lab_id:
            raise sources.Refused(f"lab {lab_id}: folder holds {lab['id']}")
        out_dir = root / "standards" / "stream" / "labs" / lab_id
        artifacts_dir = out_dir / "artifacts"
        _emit(out_dir / "index.html",
              build_page(lab_dir, out_dir, artifacts_dir), written, root)
        artifacts = lab_dir / "artifacts"
        if artifacts.is_dir():
            for artifact in sorted(artifacts.iterdir()):
                if artifact.is_file() and artifact.name != ".gitkeep":
                    _emit(artifacts_dir / artifact.name,
                          artifact.read_bytes(), written, root)
        rows.append({
            "id": lab_id,
            "title": lab["title"],
            "question": lab["question"],
            "status": status["status"],
            "by": status["by"],
            "date": status["date"],
            "base": lab["base"]["commit"],
            "url": f"/standards/stream/labs/{lab_id}/",
        })
    _emit(root / "_data" / "stream_labs.json",
          json.dumps(rows, ensure_ascii=False, indent=2) + "\n", written, root)
    print(f"Built {len(rows)} lab pages", file=sys.stderr)
    return written, rows


def build(stream, root, source_entry):
    """Write the Lab pages, their artifacts and the catalogue under `root`."""
    written, _ = build_labs(stream, root, source_entry)
    return written


def drift(stream, root, source_entry):
    """Names of built files under `root` that differ from a fresh build."""
    root = Path(root)
    with tempfile.TemporaryDirectory() as temp:
        fresh = Path(temp)
        problems = []
        for name in build(stream, fresh, source_entry):
            copy = root / name
            if not copy.is_file():
                problems.append("missing copy: " + name.as_posix())
            elif copy.read_bytes() != (fresh / name).read_bytes():
                problems.append("differs from source: " + name.as_posix())
    return problems


if __name__ == "__main__":
    raise SystemExit(sources.main(["stream", *sys.argv[1:]]))
