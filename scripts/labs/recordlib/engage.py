"""What a lab engaged, as references that resolve against the project's indexes."""
import json
import re
from pathlib import PurePosixPath

from . import labs, registers, working
from .repo import Refused, inside

HOW = ("tests", "changes", "demonstrates", "uses")
TOOLS = "design/register/tools.csv"
RELEASE_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def _sections(repo):
    path = repo.root / "design/stream.json"
    if not path.is_file():
        return []
    return json.loads(path.read_text(encoding="utf-8")).get("sections", [])


def resolve(repo, lab, ref):
    """Raise Refused unless `ref` names something the indexes know."""
    kind, _, name = ref.partition(":")
    known = False
    if kind == "element":
        index = repo.root / "design/register/elements.csv"
        known = any(row.get("id") == name for row in registers.read(index))
    elif kind == "section":
        known = any(section["id"] == name for section in _sections(repo))
    elif kind == "tool":
        known = any(row["id"] == name for row in registers.read(repo.root / TOOLS))
    elif kind == "lab":
        known = bool(labs.LAB_ID.fullmatch(name)) and (repo.root / "labs" / name / "lab.json").is_file()
    elif kind == "release":
        known = bool(RELEASE_ID.fullmatch(name)) and (repo.root / "releases" / name).is_dir()
    elif kind == "file":
        path = PurePosixPath(name)
        if name and not path.is_absolute() and ".." not in path.parts and str(path) == name:
            held = lab.folder / "files" / name
            known = held.is_file() and not held.is_symlink() or \
                working._entry(repo, working.base_tree(repo, lab), name) is not None
    elif kind == "url":
        known = name.startswith("https://") and "\n" not in name
    if not known:
        raise Refused(f"unknown reference '{ref}' (element:, section:, file:, tool:, lab: or release:; try lab find)")


def add(repo, lab, ref, how):
    if how not in HOW:
        raise Refused(f"how must be one of {', '.join(HOW)}")
    if (lab.folder / "published.json").exists():
        raise Refused(f"{lab.id} is published and does not change")
    resolve(repo, lab, ref)
    kept = [e for e in lab.data["engages"] if (e["ref"], e["how"]) != (ref, how)]
    present = [e for e in lab.data["engages"] if (e["ref"], e["how"]) == (ref, how) and not e.get("auto")]
    lab.data["engages"] = lab.data["engages"] if present else [*kept, {"ref": ref, "how": how}]
    labs.save(lab)


def with_changed_files(engages, changes):
    """The stated references, plus one for each changed file that none of them covers."""
    stated = [e for e in engages if not e.get("auto")]
    covered = {(e["ref"], e["how"]) for e in stated}
    return stated + [{"ref": f"file:{c.path}", "how": "changes", "auto": True}
                     for c in changes if (f"file:{c.path}", "changes") not in covered]


def suggestions(repo, changes):
    """Sections that list a changed file, or a folder holding it, as a source."""
    found = []
    for section in _sections(repo):
        sources = section.get("sources", [])
        if any(c.path == s or (s.endswith("/") and c.path.startswith(s)) for c in changes for s in sources):
            found.append(f"section:{section['id']}")
    return found


def find(repo, words):
    candidates = [(f"element:{r['id']}", r.get("name", r["id"]))
                  for r in registers.read(repo.root / "design/register/elements.csv")]
    candidates += [(f"section:{s['id']}", s.get("title", "")) for s in _sections(repo)]
    candidates += [(f"tool:{r['id']}", r["title"]) for r in registers.read(repo.root / TOOLS)]
    candidates += [(f"lab:{lab.id}", lab.data["title"]) for lab in labs.all_labs(repo)]
    wanted = [word.casefold() for word in words]
    return [(ref, title) for ref, title in candidates if all(w in f"{ref} {title}".casefold() for w in wanted)]
