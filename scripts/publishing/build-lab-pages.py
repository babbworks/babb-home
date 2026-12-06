#!/usr/bin/env python3
"""Build complete site pages for formal Labs in a registered source repository.

Run it with `scripts/babb-home sync stream`. The Lab ids to publish are listed
under "labs" in the stream entry of `_data/sources.json`; the generator reads
each Lab folder in the Stream checkout and writes a small site per Lab under
`standards/stream/labs/<lab-id>/`:

- `index.html` — Overview: question, what was found, a path, exhibit list.
- `exhibits/` — one tab per exhibit, as listed by `notes/landing.md`.
- `standard/` — which design sections and elements the Lab engages.
- `materials/` and `materials/<slug>/` — one readable page per note,
  evidence report and CSV table, plus the related prior-exploration files
  listed under "related" in `_data/sources.json`.
- `record/` — the complete record (the technical rundown).
- `artifacts/` — the Lab's artifacts, copied verbatim, and only once each file
  a browser could run has been read (`scripts/babb-home review stream`).

Plus a collection catalogue (`_data/labs/<collection-id>.json`) for the global
Labs resource. The Stream catalogue remains as a compatibility input for its
standard-specific Labs tab.
The work is split across `lab_markdown.py`, `lab_model.py` (what the Lab
folder says) and `lab_site.py` (the pages).

This is the Babb Home Lab-page generator (stdlib only, deterministic,
read-only w.r.t. the Lab folder, re-runnable: new materials land in the
Lab, run the sync again, the pages update in place), vendored here as the
publishing home the Lab-page routine proposed. It never writes into the
Stream checkout. Formal Labs stay distinct from the interactive labs in the
visuals catalogue: those are prototypes, these are Lab records.
"""

import csv
import hashlib
import html
import json
import re
import shlex
import sys
from pathlib import Path

import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_model  # noqa: E402
import lab_review  # noqa: E402
import lab_site  # noqa: E402
import sources  # noqa: E402
from lab_markdown import LabPageError, drop_title, md_to_html  # noqa: E402

VERSION = "2.0.0"
REQUIRED_LAB_JSON = ("id", "title", "question", "author", "created", "kind", "base")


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


def verify_frozen_record(lab_dir: Path) -> None:
    """Require an intact published.json snapshot before a Lab reaches the site."""
    manifest = lab_dir / "published.json"
    if not manifest.is_file() or manifest.is_symlink():
        raise LabPageError("Lab has not been frozen with lab publish")
    try:
        data = json.loads(read_text(manifest))
        expected = data["files"]
        if not isinstance(expected, dict):
            raise ValueError("files is not an object")
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        raise LabPageError(f"published.json is invalid: {error}")
    present = {path.relative_to(lab_dir).as_posix(): path
               for path in lab_dir.rglob("*") if path.is_file() and path != manifest}
    for relative, digest in expected.items():
        path = present.get(relative)
        if not isinstance(relative, str) or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise LabPageError("published.json has an invalid file hash entry")
        if path is None or sha256_file(path) != digest:
            raise LabPageError(f"published file changed or is missing: {relative}")
    extra = [relative for relative in present if relative not in expected and not relative.startswith("notes/")]
    if extra:
        raise LabPageError("files were added after publication: " + ", ".join(sorted(extra)))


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


def status_banner(status: dict) -> str:
    """The status banner, shared by the record and landing pages."""
    status_cls = "status-" + re.sub(r"[^a-z]", "", status["status"].lower())
    return (
        "<div class=\"banner\" role=\"status\">"
        f"<p>Status: <span class=\"{status_cls}\">{html.escape(status['status'])}</span>"
        f" · by {html.escape(status['by'])} · {html.escape(status['date'])}</p>"
        + (f"<p>{html.escape(status['learned'])}</p>" if status["learned"] else "")
        + "</div>")


def record_parts(lab_dir: Path, out_dir: Path = None, artifacts_base: Path = None,
                 site_layout: bool = False, site=None) -> list:
    """Body parts of the record page, without the document wrapper.

    `build_page` wraps these in a standalone document; the babb-home
    builder wraps them in the site layout instead (fragment mode).
    """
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
        anchor = "s-" + lab_model.slugify(title)
        return f"<h2 id=\"{anchor}\">{html.escape(title)}</h2>\n{body}"

    parts = []
    parts.append(f"<h1>{html.escape(lab['title'])}</h1>")
    parts.append(f"<p class=\"meta\">Lab <code>{html.escape(lab_id)}</code> · "
                 f"{html.escape(lab['created'])} · author "
                 f"{html.escape(lab['author'])} · kind "
                 f"{html.escape(lab['kind'])}</p>")
    parts.append(status_banner(status))

    # question
    parts.append(section("Question", f"<p>{html.escape(lab['question'])}</p>"))

    # README (the readable account)
    readme = lab_dir / "README.md"
    if readme.is_file():
        parts.append(section("What was done, what was learned",
                             site.markdown(drop_title(read_text(readme)), lab_dir) if site
                             else md_to_html(drop_title(read_text(readme)))))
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
        # Dotfiles (.gitkeep) are never published, so a link to one would break.
        rows = [r for r in inventory(art_dir) if not Path(r[0]).name.startswith(".")]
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
                    + "<p class=\"meta\">Artifacts are linked, not embedded: each link opens "
                      "the file itself.</p>")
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
            f"<td><code>{html.escape(command_text(r.get('command', '')))}</code></td>"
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
            note_html = site.markdown(text, notes_dir) if site else md_to_html(text)
            blocks.append(
                f"<details><summary><code>{html.escape(nf.name)}</code> — "
                f"{html.escape(summary)}</summary>\n{note_html}</details>")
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
    if site_layout:
        # The masthead carries the title and facts; the note below is the page footer.
        parts = parts[2:-1]
        parts.append(
            "<footer><p class=\"meta\">Built from the Lab folder; the website never edits "
            "a Lab. Base commit <code>" + html.escape(lab["base"]["commit"]) + "</code>. "
            "Status is the latest entry in the Lab's status record.</p></footer>")
    return parts


def command_text(command) -> str:
    """A recorded command as it would be typed."""
    if isinstance(command, list):
        return shlex.join(str(part) for part in command)
    return str(command)


def _scroll_tables(html_out: str) -> str:
    # Every table scrolls in place instead of widening the page (audit
    # 2026-12-01: mobile 390px overflow from wide tables).
    html_out = html_out.replace("<table>", "<div class=\"tscroll\"><table>")
    html_out = html_out.replace("</table>", "</table></div>")
    return html_out


def build_page(lab_dir: Path, out_dir: Path = None, artifacts_base: Path = None) -> str:
    """Standalone record page (the stream-repo form)."""
    lab = load_lab(lab_dir)
    doc = ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
           "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
           f"<title>{html.escape(lab['title'])} — Lab {html.escape(lab['id'])}</title>\n"
           f"<style>{CSS}</style>\n</head>\n<body>")
    return _scroll_tables(doc + "".join(record_parts(lab_dir, out_dir, artifacts_base))
                          + "</body>\n</html>\n")


def load_elements(checkout: Path) -> dict:
    """Element id -> section id, from the stream register (may be empty)."""
    path = Path(checkout) / "design" / "register" / "elements.csv"
    if not path.is_file():
        return {}
    try:
        rows = list(csv.DictReader(read_text(path).splitlines()))
    except csv.Error:
        return {}
    return {r["id"]: r["section"] for r in rows if r.get("id") and r.get("section")}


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


def load_site(stream, lab_dir, source_entry, elements, sections) -> lab_site.LabSite:
    """One Lab folder, plus its related files, ready to be drawn."""
    lab = load_lab(lab_dir)
    repo_url = "https://github.com/" + source_entry["repository"]
    source_branch = source_entry.get("branch", "main")
    collection = source_entry.get("lab_collection", {})
    collection_id = collection.get("id", "stream")
    lab_root = source_entry.get("lab_root", "labs")
    found = lab_model.materials(lab_dir)
    links = []
    for related in source_entry.get("related", {}).get(lab["id"], []):
        path = related["path"]
        if path.endswith(".md"):
            found.append(lab_model.Material(
                sources.source_file(stream, path),
                "related-" + lab_model.slugify(Path(path).stem),
                related["title"], "Before the Lab", path))
        else:
            links.append((related["title"],
                          related.get("site_url") or f"{repo_url}/blob/{source_branch}/{path}"))
    # "titles" replaces a heading the site should not repeat, such as one
    # that names the owner (Labs spec, section 4).
    titles = source_entry.get("titles", {}).get(lab["id"], {})
    for material in found:
        material.title = titles.get(material.slug, material.title)
    # Exhibits come from the Lab's own files only.
    shown, remarks = lab_model.exhibits(
        lab_dir, [m for m in found if m.group != "Before the Lab"])
    return lab_site.LabSite(
        lab=lab, lab_dir=lab_dir, status=load_status(lab_dir, lab["id"]),
        title=lab_model.display_title(lab, lab_dir),
        date=lab_model.date_label(lab["created"]),
        author=lab_model.author_label(lab["author"]),
        footprint=lab_model.footprint(lab, lab_dir, sections, elements),
        materials=found, exhibits=shown, remarks=remarks, related_links=links,
        elements=elements, repo_url=repo_url, source_branch=source_branch,
        repo_root=Path(stream), lab_root=lab_root,
        collection_id=collection_id,
        collection_name=collection.get("name", collection_id.replace("-", " ").title()),
        collection_kind=collection.get("kind", "product"),
        design_url=collection.get("design_url", "/"))


def redirect_page(target: str, title: str) -> str:
    """A small compatibility page for the former Stream-specific URLs."""
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            f"<meta http-equiv=\"refresh\" content=\"0; url={html.escape(target, quote=True)}\">\n"
            f"<link rel=\"canonical\" href=\"{html.escape(target, quote=True)}\">\n"
            f"<title>{html.escape(title)}</title></head><body>\n"
            f"<p>This Lab moved to <a href=\"{html.escape(target, quote=True)}\">its global page</a>.</p>\n"
            "</body></html>\n")


def write_site(site, root, written):
    out_dir = root / "labs" / site.collection_id / site.lab_id
    artifacts_dir = out_dir / "artifacts"
    pages = {"index.html": lab_site.overview(site)}
    if site.has("exhibits"):
        pages["exhibits/index.html"] = lab_site.exhibits_page(site)
    if site.has("standard"):
        pages["standard/index.html"] = lab_site.standard_page(site)
    if site.has("materials"):
        pages["materials/index.html"] = lab_site.materials_page(site)
    for number, material in enumerate(site.materials):
        pages[f"materials/{material.slug}/index.html"] = lab_site.material_page(site, number)
    pages["record/index.html"] = lab_site.record_page(site, record_parts(
        site.lab_dir, out_dir / "record", artifacts_dir, site_layout=True, site=site))
    for name, text in pages.items():
        _emit(out_dir / name, text, written, root)
    # Artifacts, copied verbatim: the same list that publishing review covers.
    for artifact in lab_review.artifact_files(site.lab_dir):
        _emit(artifacts_dir / artifact.name, artifact.read_bytes(), written, root)
    # Preserve the old Stream URLs as redirects while the global Lab archive
    # becomes the one canonical website route for each published record.
    if site.legacy_root:
        legacy_dir = root / site.legacy_root / site.lab_id
        for name, _ in pages.items():
            suffix = name[:-10] if name.endswith("index.html") else name
            target = site.global_url + suffix
            _emit(legacy_dir / name, redirect_page(target, site.title), written, root)
        for artifact in lab_review.artifact_files(site.lab_dir):
            name = f"artifacts/{artifact.name}"
            _emit(legacy_dir / name,
                  redirect_page(site.global_url + name, site.title), written, root)


def collection_index(collection, rows):
    cards = []
    for row in rows:
        cards.append(
            '<article class="global-lab-card"><div class="global-lab-card-heading">'
            f'<h3><a href="{html.escape(row["url"], quote=True)}">{html.escape(row["title"])}</a></h3>'
            f'<span class="global-lab-status is-{html.escape(row["status"].lower(), quote=True)}">'
            f'{html.escape(row["status"].capitalize())}</span></div>'
            f'<p class="global-lab-meta">{html.escape(row["date_label"])} · {html.escape(row["author"])}</p>'
            f'<p>{html.escape(row["question"])}</p></article>')
    title = collection.get("name", "Labs")
    summary = collection.get("summary", "")
    return ("---\nlayout: page\n"
            f"title: {json.dumps(title + ' Labs', ensure_ascii=False)}\n"
            f"permalink: /labs/{collection['id']}/\n"
            "render_with_liquid: false\n---\n"
            '<link rel="stylesheet" href="/assets/css/global-labs.css">\n'
            '<header class="global-labs-heading"><p><a href="/labs/">All labs</a></p>'
            f'<h1>{html.escape(title)} Labs</h1><p>{html.escape(summary)}</p></header>\n'
            '<main class="global-labs-collections"><div class="global-lab-grid">'
            + ("".join(cards) if cards else '<p>No published Labs in this collection yet.</p>')
            + "</div></main>\n")


def catalogue_row(site) -> dict:
    """What a Lab's card shows."""
    return {
        "id": site.lab_id,
        "title": site.title,
        "question": site.lab["question"],
        "status": site.status["status"],
        "by": site.status["by"],
        "date": site.status["date"],
        "created": site.lab["created"],
        "date_label": site.date,
        "author": site.author,
        "project": site.collection_id,
        "project_name": site.collection_name,
        "project_kind": site.collection_kind,
        "base": site.base,
        "url": site.global_url,
        "counts": {
            "exhibits": len(site.exhibits),
            "materials": len(site.materials) + len(site.related_links),
            "runs": len(evidence_runs(site.lab_dir)),
            "pages": len(list((site.lab_dir / "artifacts").glob("*.html"))),
        },
        "footprint": site.footprint.cells,
        "footprint_proposed": site.footprint.proposed,
        "footprint_label": site.footprint.label,
        "footprint_description": site.footprint.description,
        "touched": site.footprint.touched,
    }


def build_labs(stream, root, source_entry):
    """(written paths, catalogue rows) for every Lab listed in the config."""
    stream, root = Path(stream).resolve(), Path(root)
    elements = load_elements(stream)
    sections = lab_model.load_sections(stream)
    written, rows = [], []
    lab_ids = source_entry.get("labs", [])
    lab_root = source_entry.get("lab_root", "labs")
    collection = source_entry.get("lab_collection", {})
    if not re.fullmatch(r"[A-Za-z0-9._-]+", lab_root) or lab_root in (".", ".."):
        raise sources.Refused("lab_root must be one directory directly under the repository root")
    collection_id = collection.get("id", "stream")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", collection_id):
        raise sources.Refused("lab_collection.id must be lowercase kebab-case")
    # Before anything is read or written: no links, and every artifact reviewed.
    lab_review.require([sources.source_file(stream, f"{lab_root}/{lab_id}") for lab_id in lab_ids],
                       source_entry.get(lab_review.RECORD, {}))
    for lab_id in lab_ids:
        try:
            lab_dir = sources.source_file(stream, f"{lab_root}/{lab_id}")
            verify_frozen_record(lab_dir)
            if load_lab(lab_dir)["id"] != lab_id:
                raise LabPageError("folder holds another Lab")
            site = load_site(stream, lab_dir, source_entry, elements, sections)
            site.legacy_root = collection.get("legacy_root", "")
            write_site(site, root, written)
        except (LabPageError, sources.Refused) as error:
            raise sources.Refused(f"lab {lab_id}: {error}")
        rows.append(catalogue_row(site))
    collection_path = root / "_data" / "labs" / f"{collection_id}.json"
    collection_data = {
        "id": collection_id,
        "name": collection.get("name", collection_id.replace("-", " ").title()),
        "kind": collection.get("kind", "product"),
        "summary": collection.get("summary", ""),
        "labs": rows,
    }
    _emit(collection_path, json.dumps(collection_data, ensure_ascii=False, indent=2) + "\n",
          written, root)
    _emit(root / "labs" / collection_id / "index.html",
          collection_index(collection_data, rows), written, root)
    if collection_id == "stream":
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
