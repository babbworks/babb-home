"""Evidence: recorded runs, dated notes and attached files."""
import json
import os
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from . import registers, working
from .repo import Refused, inside, sha256

RUNS = "runs.jsonl"
NOTES = "notes.jsonl"
GENERATED = (RUNS, NOTES)


def _published(lab):
    return (lab.folder / "published.json").exists()


def _now():
    return datetime.now(timezone.utc)


def _append(path, record):
    if path.is_symlink():
        raise Refused(f"{path.name} is a symbolic link")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def cache_path(lab):
    root = Path(os.environ.get("BABB_LAB_CACHE") or "~/.cache").expanduser()
    return root / "babb-labs" / lab.folder.parent.parent.name / lab.id


def places(repo, lab):
    """Machine paths and what is written in their place."""
    pairs = []
    for path, label in ((working.work_path(lab), "<work>"), (lab.folder, "<lab>"), (cache_path(lab), "<cache>"),
                        (repo.root, "<repo>"), (Path.home(), "~")):
        for form in {str(path), str(Path(path).resolve())}:
            if len(form) > 1:
                pairs.append((form, label))
    return pairs


def redact(data, places):
    """`data` with each path replaced, longest first; returns (bytes, replacements)."""
    count = 0
    for path, label in sorted(places, key=lambda pair: len(pair[0]), reverse=True):
        needle = path.encode("utf-8", errors="surrogateescape")
        count += data.count(needle)
        data = data.replace(needle, label.encode())
    return data, count


def runs(lab):
    path = lab.folder / "evidence" / RUNS
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def run(repo, lab, command, by):
    """Save the lab, run `command` in its working folder and record what happened."""
    registers.require_author(repo, by)
    if not command:
        raise Refused("give the command to run after --")
    if _published(lab):
        raise Refused(f"{lab.id} is published; start a new lab to run more tests")
    in_place = lab.data["kind"] == "in-place"
    work = working.work_path(lab)
    if in_place and not (work / ".git").is_file():
        raise Refused(f"no working folder; run: record.py lab open {lab.id}")

    def capture():
        """The state under test: saved changes, or the untouched base of work in place."""
        if in_place:
            return working.working_changes(repo, working.base_tree(repo, lab), work)[0]
        return working.save_lab(repo, lab)

    present = capture()
    if in_place and present:
        raise Refused(f"{work} differs from the base; an in-place lab records tests of the files at its base")
    before = working.state_hash(present)
    home = inside(lab.folder, "evidence")
    home.mkdir(exist_ok=True)
    started, clock = _now(), time.monotonic()
    try:
        done = subprocess.run(command, cwd=work, capture_output=True,
                              env={**os.environ, "CARGO_TARGET_DIR": str(cache_path(lab))})
        code, out, err = done.returncode, done.stdout, done.stderr
    except OSError as failure:
        code, out, err = 127 if isinstance(failure, FileNotFoundError) else 126, b"", f"{failure}\n".encode()
    seconds = round(time.monotonic() - clock, 3)
    run_id = started.strftime("%Y%m%dT%H%M%S%fZ")
    record = {"id": run_id, "time": started.isoformat(timespec="seconds"), "by": by, "command": [],
              "base": lab.data["base"]["commit"], "state": before, "exit": code, "seconds": seconds}
    replaced = 0
    for argument in command:
        clean, count = redact(argument.encode("utf-8", errors="surrogateescape"), places(repo, lab))
        record["command"].append(clean.decode("utf-8", errors="replace"))
        replaced += count
    for stream, data in (("stdout", out), ("stderr", err)):
        clean, count = redact(data, places(repo, lab))
        replaced += count
        name = f"{run_id}.{stream}"
        with open(inside(home, name), "xb") as handle:
            handle.write(clean)
        record[stream] = {"file": name, "sha256": sha256(clean)}
    after = working.state_hash(capture())
    record.update(redactions=replaced, changed_files=after != before)
    _append(home / RUNS, record)
    return record


def note(repo, lab, text, by):
    registers.require_author(repo, by)
    moment = _now()
    if _published(lab):
        folder = inside(lab.folder, "notes")
        folder.mkdir(exist_ok=True)
        path = folder / f"{moment.strftime('%Y%m%dT%H%M%S%fZ')}.md"
        with open(path, "x", encoding="utf-8") as handle:
            handle.write(f"{moment.isoformat(timespec='seconds')} · {by}\n\n{text}\n")
        return path
    path = inside(lab.folder, "evidence") / NOTES
    _append(path, {"time": moment.isoformat(timespec="seconds"), "by": by, "text": text})
    return path


def attach(lab, source, kind):
    """Copy a file into artifacts/ or evidence/ without overwriting anything."""
    if _published(lab):
        raise Refused(f"{lab.id} is published and does not change")
    source = Path(source)
    if source.is_symlink():
        raise Refused(f"{source.name} is a symbolic link")
    if not source.is_file():
        raise Refused(f"no file at {source}")
    folder = inside(lab.folder, {"artifact": "artifacts", "evidence": "evidence"}[kind])
    folder.mkdir(exist_ok=True)
    target = folder / source.name
    if target.exists() or target.is_symlink() or (kind == "evidence" and source.name in GENERATED):
        raise Refused(f"{folder.name}/{source.name} already exists or is written by this tool; rename the file")
    shutil.copyfile(source, target)
    return target
