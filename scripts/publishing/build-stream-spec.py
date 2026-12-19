#!/usr/bin/env python3
"""Build the Stream Spec page's data from the Stream repository's version register.

Run it with `scripts/babb-home sync stream`. It reads `spec/versions/index.json`
and the file each version names, and writes `_data/spec/stream.json`: for every
version its state (lab, release, issues, discussions), a contents breakdown and
the spec text as HTML. Adding a version to the register is the whole job; this
builder, the page and the tests need no change.

Deterministic, stdlib only, read-only with respect to the Stream checkout.
"""
import csv
import hashlib
import html
import json
import posixpath
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources  # noqa: E402
from lab_markdown import md_to_html  # noqa: E402

REGISTER = "spec/versions/index.json"
OUTPUT = "_data/spec/stream.json"
STATUSES = {
    "draft": "Working draft",
    "under-consideration": "Under consideration",
    "adopted": "Adopted",
    "released": "Released",
    "superseded": "Superseded",
}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9.\-]*$")
LINK = re.compile(r"https://github\.com/[\w.\-]+/[\w.\-]+/(issues|discussions|pull)/\d+$")
FIELDS = {"id", "label", "title", "date", "summary", "format", "source", "related", "status",
          "labs", "release", "issues", "discussions", "supersedes"}
HEADING = re.compile(r"^(#{1,4})\s+(.*)$")
NUMBERED = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.*)$")
RENDERED = re.compile(r"<h([2-5])>(.*?)</h\1>", re.S)
TAGS = re.compile(r"<[^>]+>")


def _plain(text):
    return re.sub(r"[`*]", "", text).strip()


def _slug(prefix, number, title, taken):
    base = prefix + "-" + ("s" + number.replace(".", "-") if number else re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "part")
    slug, n = base, 2
    while slug in taken:
        slug, n = f"{base}-{n}", n + 1
    taken.add(slug)
    return slug


def _first_sentence(text):
    text = re.sub(r"\s+", " ", _plain(re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)))
    cut = re.search(r"(?<=[.!?])\s", text)
    sentence = text[:cut.start()] if cut else text
    return sentence if len(sentence) <= 220 else sentence[:217].rstrip() + "…"


PROSE_NO = re.compile(r"^(\||[-*+]\s|\d+[.)]\s|>|```|---|#)")


def _is_prose(line):
    stripped = line.strip()
    return bool(stripped) and not PROSE_NO.match(stripped) and not line.startswith(" ")


HREF = re.compile(r'href="([^"]+)"')


def _rewrite_relative_links(body, repo, source):
    """Relative links in a spec text point at repository files, not site paths."""
    base = posixpath.dirname(source)

    def replace(match):
        href = match.group(1)
        if href.startswith(("#", "/", "http://", "https://", "mailto:")):
            return match.group(0)
        path, _, fragment = href.partition("#")
        resolved = posixpath.normpath(posixpath.join(base, path))
        if resolved.startswith("../") or resolved == "..":
            return match.group(0)
        suffix = f"#{fragment}" if fragment else ""
        return f'href="{repo}/blob/HEAD/{resolved}{suffix}"'

    return HREF.sub(replace, body)


def markdown_version(text, prefix, repo="", source=""):
    """(contents, html) for a Markdown spec: `#` title, `##` parts, `###` and `####` below."""
    lines = text.splitlines()
    taken, parts, current = set(), [], None
    fence = False
    for index, line in enumerate(lines):
        if line.startswith("```"):
            fence = not fence
        match = None if fence else HEADING.match(line)
        if not match or len(match.group(1)) == 1:
            if current is not None and "summary" not in current and not match and _is_prose(line):
                current["summary"] = _first_sentence(line)
            continue
        level = len(match.group(1)) - 1                      # 1 = part, 2 = section, 3 = subsection
        title = _plain(match.group(2))
        numbered = NUMBERED.match(title)
        number, label = (numbered.group(1), numbered.group(2)) if numbered else ("", title)
        entry = {"id": _slug(prefix, number, label, taken), "number": number, "title": label, "level": level, "children": []}
        if level == 1:
            parts.append(entry)
            current = entry
        elif parts:
            parts[-1]["children"].append(entry)
            current = entry
    body = md_to_html("\n".join(lines[1:] if lines and lines[0].startswith("# ") else lines))
    if repo and source:
        body = _rewrite_relative_links(body, repo, source)
    ids = iter(_ids_in_order(parts))

    def put_id(match):
        level, inner = match.group(1), match.group(2)
        return f'<h{level} id="{html.escape(next(ids), quote=True)}">{inner}</h{level}>'

    return parts, RENDERED.sub(put_id, body)


def _ids_in_order(parts):
    for part in parts:
        yield part["id"]
        for child in part["children"]:
            yield child["id"]


def text_version(text, prefix):
    """(contents, html) for a plain-text spec whose parts are capitalised lines at column 0."""
    taken, parts = set(), []
    for line in text.splitlines():
        if line and not line[0].isspace() and line == line.upper() and re.search(r"[A-Z]{3}", line):
            title = line.title().replace("Json", "JSON")
            parts.append({"id": _slug(prefix, "", title, taken), "number": "", "title": title,
                          "level": 1, "children": [], "summary": ""})
    marked = []
    names = {part["title"].upper(): part["id"] for part in parts}
    for line in text.splitlines():
        if line in names:
            marked.append(f'<span id="{html.escape(names[line], quote=True)}" class="spec-text-part">{html.escape(line)}</span>')
        else:
            marked.append(html.escape(line))
    return parts, '<pre class="spec-text"><code>' + "\n".join(marked) + "</code></pre>"


def _labs_table(checkout):
    path = checkout / "labs/labs.csv"
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8", newline="") as handle:
        return {row["id"]: row for row in csv.DictReader(handle)}


def problems_in(register, checkout):
    found = []
    versions = register.get("versions", [])
    ids = [v.get("id") for v in versions]
    if register.get("schema") != 1:
        found.append("register schema must be 1")
    if len(set(ids)) != len(ids):
        found.append("register ids are not unique")
    if register.get("default") not in ids:
        found.append("register default is not a listed version")
    for v in versions:
        if set(v) != FIELDS:
            found.append(f"{v.get('id', '?')}: fields differ from the register contract")
        elif v["status"] not in STATUSES or v["format"] not in ("markdown", "text"):
            found.append(f"{v['id']}: unknown status or format")
        elif not isinstance(v["id"], str) or not ID.match(v["id"]):
            found.append(f"{v['id']!r}: id may use letters, digits, dots and hyphens only")
        elif v["supersedes"] is not None and v["supersedes"] not in ids:
            found.append(f"{v['id']}: supersedes an unlisted version")
        else:
            for path in [v["source"], *[r.get("path", "") for r in v["related"]]]:
                parts = str(path).rstrip("/").split("/")
                if str(path).startswith("/") or ".." in parts or "" in parts:
                    found.append(f"{v['id']}: {path!r} must be a relative path inside the repository")
            for kind in ("issues", "discussions"):
                for link in v[kind]:
                    if not isinstance(link, dict) or set(link) != {"title", "url"} \
                            or not isinstance(link["title"], str) or not LINK.match(str(link["url"])):
                        found.append(f"{v['id']}: each {kind[:-1]} needs a title and a GitHub {kind[:-1]} url")
    return found


def compose(checkout, source_entry):
    """The data the page renders, as text."""
    checkout = Path(checkout).resolve()
    register_path = sources.source_file(checkout, REGISTER)
    if not register_path.is_file():
        raise sources.Refused(f"missing source: {REGISTER}")
    register = json.loads(register_path.read_text(encoding="utf-8"))
    found = problems_in(register, checkout)
    if found:
        raise sources.Refused("spec register: " + "; ".join(found))
    repo = "https://github.com/" + source_entry["repository"]
    published = set(source_entry.get("labs", []))
    labs = _labs_table(checkout)
    superseded_by = {v["supersedes"]: v["id"] for v in register["versions"] if v["supersedes"]}
    out = []
    for v in register["versions"]:
        origin = sources.source_file(checkout, v["source"])
        if not origin.is_file():
            raise sources.Refused(f"{v['id']}: missing source {v['source']}")
        raw = origin.read_bytes()
        text = raw.decode("utf-8")
        if v["format"] == "markdown":
            contents, body = markdown_version(text, v["id"], repo, v["source"])
        else:
            contents, body = text_version(text, v["id"])
        lab_rows = []
        for lab_id in v["labs"]:
            row = labs.get(lab_id, {})
            lab_rows.append({"id": lab_id, "title": row.get("title", lab_id), "status": row.get("status", ""),
                             "url": f"/standards/stream/labs/{lab_id}/" if lab_id in published else None,
                             "source_url": f"{repo}/tree/HEAD/labs/{lab_id}"})
        related = [{"label": r["label"], "url": f"{repo}/blob/HEAD/{r['path']}"} for r in v["related"]]
        out.append({
            **{k: v[k] for k in ("id", "label", "title", "date", "summary", "format", "status", "release",
                                 "issues", "discussions", "supersedes")},
            "status_label": STATUSES[v["status"]],
            "superseded_by": superseded_by.get(v["id"]),
            "labs": lab_rows,
            "related": related,
            "source_path": v["source"],
            "source_url": f"{repo}/blob/HEAD/{v['source']}",
            "source_sha256": hashlib.sha256(raw).hexdigest(),
            "lines": len(text.splitlines()),
            "contents": contents,
            "html": body,
        })
    data = {"repository": repo, "default": register["default"], "versions": out}
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def build(checkout, root, source_entry):
    path = Path(root) / OUTPUT
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(compose(checkout, source_entry), encoding="utf-8")
    print("Built the Spec page data", file=sys.stderr)
    return [Path(OUTPUT)]


def drift(checkout, root, source_entry):
    path = Path(root) / OUTPUT
    fresh = compose(checkout, source_entry)
    if not path.is_file():
        return [f"missing copy: {OUTPUT}"]
    return [] if path.read_text(encoding="utf-8") == fresh else [f"differs from source: {OUTPUT}"]
