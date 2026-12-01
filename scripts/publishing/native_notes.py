"""Notes that live on this site, listed in the same register as Telegraph notes.

Write a page with front matter, then record it:

    scripts/babb-home note register notes/my-note.md
    scripts/babb-home note check

Without a `section` the note belongs to the company. Rows follow
docs/publishing/native-posts.md.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REGISTER = "_data/telegraph/posts.json"
COMPANY = "company"
REQUIRED = ("title", "date", "excerpt", "category", "permalink")


class NoteError(Exception):
    """A page that cannot be listed as it stands."""


def _rows(root: Path) -> list:
    return json.loads((root / REGISTER).read_text(encoding="utf-8"))


def _front_matter(path: Path) -> dict:
    parts = path.read_text(encoding="utf-8").split("---\n", 2)
    if len(parts) < 3 or parts[0].strip():
        raise NoteError(f"{path.name} has no front matter")
    return yaml.safe_load(parts[1]) or {}


def row_for(root: Path, relative: str) -> dict:
    """The register row a page asks for, after checking its details."""
    root = Path(root).resolve()
    path = (root / relative).resolve()
    if root not in path.parents or not path.is_file():
        raise NoteError(f"no such file in the site: {relative}")
    front = _front_matter(path)
    # A page whose browser title differs from the note's name says so in `note_title`.
    front["title"] = front.get("note_title") or front.get("title")
    missing = [key for key in REQUIRED if not front.get(key)]
    if missing:
        raise NoteError(f"{relative} is missing: {', '.join(missing)}")
    date = str(front["date"])[:10]
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        raise NoteError(f"{relative}: date must be YYYY-MM-DD, not {date!r}")
    taxonomy = json.loads((root / "_data/telegraph/taxonomy.json").read_text(encoding="utf-8"))
    categories = [c["id"] for c in taxonomy["categories"]]
    if front["category"] not in categories:
        raise NoteError(f"{relative}: category must be one of {', '.join(categories)}")
    catalog = yaml.safe_load((root / "_data/catalog.yml").read_text(encoding="utf-8"))
    section = front.get("section") or COMPANY
    if section != COMPANY and section not in [item["id"] for item in catalog["items"]]:
        raise NoteError(f"{relative}: unknown section {section!r}; use a catalogue id, "
                        "or leave it out for a company note")
    source = path.relative_to(root).as_posix()
    return {
        "id": "bn-" + hashlib.sha256(source.encode()).hexdigest()[:12],
        "title": str(front["title"]),
        "excerpt": str(front["excerpt"]),
        "section": section,
        "category": front["category"],
        "tags": list(front.get("tags") or []),
        "date": date,
        "status": "live",
        "source": "native",
        "local_url": front["permalink"],
        "source_path": source,
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def register(root: Path, relative: str) -> dict:
    """Add the page to the register, or bring its row up to date."""
    root = Path(root)
    new = row_for(root, relative)
    rows = _rows(root)
    at = next((i for i, r in enumerate(rows) if r.get("source_path") == new["source_path"]), None)
    if at is not None and rows[at].get("source") != "native":
        raise NoteError(f"{relative} is already published on Telegraph")
    clash = [r for i, r in enumerate(rows)
             if i != at and r.get("status") == "live" and r.get("local_url") == new["local_url"]]
    if clash:
        raise NoteError(f"{relative}: {new['local_url']} already belongs to {clash[0]['title']!r}")
    if at is None:
        rows.append(new)
    else:
        new["id"] = rows[at]["id"]
        rows[at] = new
    target = root / REGISTER
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, target)
    return new


def problems(root: Path) -> list:
    """Rows that no longer match their pages."""
    found = []
    for row in _rows(Path(root)):
        if row.get("source") != "native":
            continue
        try:
            current = row_for(root, row.get("source_path", ""))
        except NoteError as error:
            found.append(str(error))
            continue
        changed = [key for key, value in current.items() if key != "id" and row.get(key) != value]
        if changed:
            found.append(f"{row['source_path']} changed ({', '.join(changed)}); "
                         f"run: scripts/babb-home note register {row['source_path']}")
    return found


def main(argv=None, root=ROOT) -> int:
    parser = argparse.ArgumentParser(prog="babb-home note", description="List on-site pages as notes")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("register", help="add or update a note page in the register")
    add.add_argument("files", nargs="+")
    commands.add_parser("check", help="report rows that no longer match their pages")
    args = parser.parse_args(argv)
    if args.command == "check":
        found = problems(root)
        print("\n".join(found) if found else "note check: every on-site note matches its page")
        return 1 if found else 0
    for relative in args.files:
        try:
            row = register(root, relative)
        except NoteError as error:
            print(f"note register: {error}")
            return 1
        print(f"Listed {row['title']!r} under {row['section']} at {row['local_url']}")
    return 0
