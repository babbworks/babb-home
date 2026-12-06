"""Lab status, kept as an append-only list, and the generated lab tables.

The latest row for a lab is its status, so a later decision revises the reading
without changing the lab.
"""
import csv
import io
import json
from datetime import date as calendar

from . import labs, registers
from .repo import Refused, inside

STATUSES = ("open", "accepted", "rejected", "deferred", "withdrawn", "superseded")
OWNER = "peers8862"
STATUS = "labs/status.csv"
STATUS_COLUMNS = ["date", "lab", "status", "by", "learned"]
LAB_COLUMNS = ["id", "title", "question", "author", "created", "kind", "base", "status", "learned", "published",
               "engagements"]


def rows(repo):
    return registers.read(repo.root / STATUS)


def latest(repo):
    return {row["lab"]: row for row in rows(repo)}


def append(repo, lab_id, status, by, date, learned=""):
    lab = labs.load(repo, lab_id)
    registers.require_author(repo, by)
    if status not in STATUSES:
        raise Refused(f"status must be one of {', '.join(STATUSES)}")
    try:
        calendar.fromisoformat(date)
    except ValueError:
        raise Refused(f"date must be YYYY-MM-DD, not '{date}'")
    if by != OWNER:
        if status in ("accepted", "rejected"):
            raise Refused(f"{status} records the owner's decision; only {OWNER} can set it")
        if by != lab.data["author"]:
            raise Refused(f"only the lab's author or {OWNER} can change its status")
        if latest(repo).get(lab_id, {}).get("by") == OWNER:
            raise Refused(f"{OWNER} set the current status; only {OWNER} can change it")
    if status == "rejected" and not learned.strip():
        raise Refused("a rejected lab needs --learned: say what it showed")
    path = inside(repo.root, STATUS)
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = path.read_text(encoding="utf-8") if path.is_file() else ",".join(STATUS_COLUMNS) + "\n"
    if not existing.endswith("\n"):
        existing += "\n"
    line = io.StringIO()
    csv.writer(line, lineterminator="\n").writerow([date, lab_id, status, by, learned])
    path.write_text(existing + line.getvalue(), encoding="utf-8")


def _published_on(record):
    """The publication date in a published.json, or "" when there is none."""
    if not record.is_file():
        return ""
    try:
        return str(json.loads(record.read_text(encoding="utf-8")).get("date", ""))
    except (ValueError, AttributeError, UnicodeError, OSError):
        raise Refused(f"{record.parent.name}/published.json cannot be read")


def build(repo):
    """The generated tables as {file name: CSV text}."""
    current, table, links = latest(repo), [], []
    for lab in labs.all_labs(repo):
        published = lab.folder / "published.json"
        row = current.get(lab.id, {})
        base = lab.data["base"]
        table.append({
            "id": lab.id, "title": lab.data["title"], "question": lab.data["question"], "author": lab.data["author"],
            "created": lab.data["created"], "kind": lab.data["kind"], "base": base["from"] or base["commit"],
            "status": row.get("status", ""), "learned": row.get("learned", ""),
            "published": _published_on(published),
            "engagements": len(lab.data["engages"])})
        links += [{"lab": lab.id, "ref": e["ref"], "how": e["how"]} for e in lab.data["engages"]]
    return {"labs.csv": registers.text(LAB_COLUMNS, table),
            "engagements.csv": registers.text(["lab", "ref", "how"], links)}


def write_index(repo):
    for name, text in build(repo).items():
        path = inside(repo.root, f"labs/{name}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
