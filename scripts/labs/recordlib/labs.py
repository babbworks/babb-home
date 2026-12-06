"""Lab folders: their names, their contents and lab.json."""
import json
import os
import re
from dataclasses import dataclass
from datetime import date as calendar
from pathlib import Path

from . import registers
from .repo import MAIN, Refused, inside

LAB_ID = re.compile(r"\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")
COMMIT = re.compile(r"[0-9a-f]{40}")
BASE_FROM = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")  # a lab id or a release id

GUIDE = """# Lab {id}

Question: {question}
Base: {base}
Working folder: {work}

- Read the project README and the relevant product or standard guidance first.
- Change files in the working folder, never in `files/`. Run
  `scripts/labs/record.py --project {project} --repo <repo> lab save {id}` from
  the Babb Home checkout to capture them.
- Run every test through `scripts/labs/record.py --project {project} --repo <repo> lab test {id} --by <author> -- <command>`.
  Never write or edit anything in `evidence/` by hand.
- Record what you touched with `scripts/labs/record.py --project {project} --repo <repo> lab engage`.
- Keep failed attempts. Say what each one showed in `README.md`.
- Put no secrets, personal data or paths from this machine in the lab.
- Do not mark a lab accepted or rejected unless the owner decided it.
- A published lab does not change. Add to `notes/` or start a new lab.
"""

README = """# {title}

## Question

{question}

## What was done

## What was learned
"""


@dataclass
class Lab:
    id: str
    folder: Path
    data: dict


def folder(repo, lab_id):
    if not LAB_ID.fullmatch(lab_id):
        raise Refused(f"'{lab_id}' is not a lab id (YYYY-MM-DD-title-author)")
    return inside(repo.root, f"labs/{lab_id}")


def new_id(date, title, author):
    try:
        calendar.fromisoformat(date)
    except ValueError:
        raise Refused(f"date must be YYYY-MM-DD, not '{date}'")
    slug = "-".join(re.findall(r"[a-z0-9]+", title.lower()))
    if not slug:
        raise Refused(f"the title '{title}' has no letters or digits to name a folder with")
    return f"{date}-{slug}-{author}"


def work_label(lab_id):
    """The working folder as written into the lab: never a path from one machine."""
    name = f"<repo>--lab--{lab_id}"
    if os.environ.get("BABB_LAB_WORK"):
        return f"$BABB_LAB_WORK/{name}"
    return f"~/work/{name}"


def resolve_base(repo, ref):
    """{"commit", "from"} for a new lab's base."""
    main_ref = repo.main_ref()
    if not repo.has_main():
        raise Refused(f"{main_ref} is not here; fetch it first")
    if ref and LAB_ID.fullmatch(ref):
        parent = load(repo, ref)
        if not (parent.folder / "published.json").is_file():
            raise Refused(f"lab {ref} is not published, so it cannot be a base")
        return {"commit": parent.data["base"]["commit"], "from": ref}
    sha = repo.commit(ref or main_ref)
    if not repo.on_main(sha):
        raise Refused(f"base {sha[:12]} is not on {main_ref}")
    return {"commit": sha, "from": None}


def save(lab):
    path = lab.folder / "lab.json"
    if path.is_symlink():
        raise Refused(f"{lab.id}/lab.json is a symbolic link")
    path.write_text(json.dumps(lab.data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _invalid(lab_id, data):
    """What is wrong with a lab.json, or None. Lab folders arrive from other people."""
    def text(value):
        return isinstance(value, str)

    if not isinstance(data, dict):
        return "it is not an object"
    for key in ("id", "title", "question", "author", "created"):
        if not text(data.get(key)):
            return f"{key} must be text"
    if data["id"] != lab_id:
        return "id does not match the folder name"
    if data.get("kind") not in ("changes", "in-place"):
        return "kind must be changes or in-place"
    base = data.get("base")
    if not isinstance(base, dict) or not text(base.get("commit")) or not COMMIT.fullmatch(base["commit"]):
        return "base.commit must be a full commit id"
    if base.get("from") is not None and not (text(base["from"]) and BASE_FROM.fullmatch(base["from"])):
        return "base.from must be a lab id, a release id or null"
    lists = ["removed"] + (["paths"] if data["kind"] == "in-place" else [])
    for key in lists:
        if not isinstance(data.get(key), list) or not all(text(item) for item in data[key]):
            return f"{key} must be a list of text"
    engages = data.get("engages")
    if not isinstance(engages, list) or not all(
            isinstance(e, dict) and text(e.get("ref")) and text(e.get("how")) for e in engages):
        return "engages must be a list of {ref, how}"
    return None


def load(repo, lab_id):
    home = folder(repo, lab_id)
    path = inside(repo.root, f"labs/{lab_id}/lab.json")
    if not path.is_file():
        raise Refused(f"no lab {lab_id}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeError):
        raise Refused(f"labs/{lab_id}/lab.json cannot be read as JSON")
    wrong = _invalid(lab_id, data)
    if wrong:
        raise Refused(f"labs/{lab_id}/lab.json: {wrong}")
    return Lab(lab_id, home, data)


def names(repo):
    """Every folder under labs/ that holds a lab.json, readable or not."""
    root = repo.root / "labs"
    if not root.is_dir():
        return []
    return [p.name for p in sorted(root.iterdir()) if (p / "lab.json").is_file()]


def all_labs(repo):
    return [load(repo, name) for name in names(repo)]


def create(repo, title, question, author, base, date, in_place):
    registers.require_author(repo, author)
    lab_id = new_id(date, title, author)
    home = folder(repo, lab_id)
    if home.exists():
        raise Refused(f"lab {lab_id} already exists")
    chosen = resolve_base(repo, base)
    for path in in_place:
        parts = Path(path).parts
        if not parts or Path(path).is_absolute() or ".." in parts or \
                repo.run("cat-file", "-e", f"{chosen['commit']}:{path.rstrip('/')}").returncode:
            raise Refused(f"in-place path {path} is not in the base commit")
    data = {"id": lab_id, "title": title, "question": question, "author": author, "created": date,
            "kind": "in-place" if in_place else "changes", "base": chosen, "removed": [], "engages": []}
    if repo.project_id:
        data["project"] = repo.project_id
    if in_place:
        data["paths"] = list(in_place)
    home.mkdir(parents=True)
    lab = Lab(lab_id, home, data)
    save(lab)
    stated = chosen["commit"] + (f" (from {chosen['from']})" if chosen["from"] else "")
    (home / "AGENTS.md").write_text(
        GUIDE.format(id=lab_id, question=question, base=stated, work=work_label(lab_id),
                     project=repo.project_id or "<project>"), encoding="utf-8")
    (home / "CLAUDE.md").write_text("@AGENTS.md\n", encoding="utf-8")
    (home / "README.md").write_text(README.format(title=title, question=question), encoding="utf-8")
    for name in ([] if in_place else ["files"]) + ["artifacts", "evidence", "notes"]:
        (home / name).mkdir()
        (home / name / ".gitkeep").write_text("")
    from . import status  # status reads labs from here
    status.append(repo, lab_id, "open", author, date)
    return lab
