"""Checking labs, and freezing them when they are published."""
import json
import os
import re
import tempfile
from datetime import date as calendar
from pathlib import Path

from . import engage, evidence, labs, registers, status, working
from .repo import Refused, sha256

def _main(repo):
    return repo.main_ref()

LIMIT = 5 * 1024 * 1024
RECORD = "published.json"
DERIVED = (RECORD, "files.csv", "changes.patch")  # made by publishing, not written by an author
UNREADABLE = (ValueError, KeyError, TypeError, AttributeError, UnicodeError, OSError)
SECRETS = [re.compile(pattern) for pattern in (
    rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----",
    rb"\bgh[opsur]_[A-Za-z0-9]{20,}",
    rb"\bgithub_pat_[A-Za-z0-9_]{20,}",
    rb"\bsk-[A-Za-z0-9_-]{20,}",
    rb"\bAKIA[0-9A-Z]{16}\b")]
HOME_PATH = re.compile(rb"(?<![A-Za-z0-9._-])/(?:home|Users)/[A-Za-z0-9._-]+")


def _published(lab):
    return (lab.folder / RECORD).is_file()


def _contents(lab):
    """(path inside the lab, full path) for every file and link in it."""
    for current, folders, names in os.walk(lab.folder):
        links = [name for name in folders if os.path.islink(os.path.join(current, name))]
        for name in sorted(names + links):
            path = Path(current) / name
            yield path.relative_to(lab.folder).as_posix(), path


def _machine_roots(repo, lab):
    found = set()
    for root in (repo.root, Path.home(), working.work_path(lab).parent):
        for form in (str(root), str(Path(root).resolve())):
            if len(form) > 1:
                found.add(form.encode("utf-8", errors="surrogateescape"))
    return found


def _has_machine_path(data, roots):
    return bool(HOME_PATH.search(data)) or any(root + b"/" in data for root in roots)


def _integrity(repo, lab):
    """What must never be committed: links, secrets, machine paths and files Git would drop."""
    problems, tree, roots, listed = [], None, _machine_roots(repo, lab), []
    try:
        tree = working.base_tree(repo, lab)
    except Refused:
        pass  # reported with the base; without it every line counts as added
    for relative, path in _contents(lab):
        name = f"labs/{lab.id}/{relative}"
        listed.append(name)
        if path.is_symlink():
            problems.append(f"{name} is a symbolic link")
            continue
        if path.name == ".env" or path.suffix == ".pem":
            problems.append(f"{name}: .env and .pem files hold secrets")
        if relative in DERIVED:
            continue
        data = path.read_bytes()
        if tree and relative.startswith("files/"):
            before = repo.file_at(tree, relative[len("files/"):])
            if before is not None:
                known = set(before.split(b"\n"))
                data = b"\n".join(line for line in data.split(b"\n") if line not in known)
        if any(pattern.search(data) for pattern in SECRETS):
            problems.append(f"{name} looks like a secret")
        if _has_machine_path(data, roots):
            problems.append(f"{name} contains a machine path")
    names = "".join(f"{name}\0" for name in listed).encode("utf-8", errors="surrogateescape")
    ignored = repo.run("check-ignore", "--no-index", "-z", "--stdin", data=names).stdout.decode(errors="replace")
    problems += [f"Git ignores {name}, so it would not be committed" for name in ignored.split("\0") if name]
    return problems


def _earlier_runs(repo, lab):
    if lab.data["kind"] == "in-place":
        return []
    try:
        now = working.state_hash(working.lab_changes(repo, lab))
        return [f"{lab.id}: run {run['id']} tested an earlier state of the files"
                for run in evidence.runs(lab) if run["state"] != now]
    except (Refused, *UNREADABLE):
        return []


def _blockers(repo, lab):
    """Why this lab cannot be published yet (integrity aside)."""
    problems = []
    base = lab.data["base"]
    if not repo.on_main(base["commit"]):
        problems.append(f"{lab.id}: base {base['commit'][:12]} is not on {_main(repo)}")
    parent = base.get("from")
    if parent and labs.LAB_ID.fullmatch(parent) and not _published(labs.load(repo, parent)):
        problems.append(f"{lab.id}: base lab {parent} is not published")
    try:
        tree = working.base_tree(repo, lab)
        recorded = working.lab_changes(repo, lab)
        work = working.work_path(lab)
        if lab.data["kind"] == "changes" and (work / ".git").is_file():
            present, _ = working.working_changes(repo, tree, work)
            if working.state_hash(present) != working.state_hash(recorded):
                problems.append(f"{lab.id}: files/ differs from the working folder; run lab save")
    except Refused as refusal:
        problems.append(f"{lab.id}: {refusal}")
    for entry in lab.data["engages"]:
        try:
            engage.resolve(repo, lab, entry["ref"])
        except Refused as refusal:
            problems.append(f"{lab.id}: {refusal}")
    readme = lab.folder / "README.md"
    template = labs.README.format(title=lab.data["title"], question=lab.data["question"])
    held = [r for r, _ in _contents(lab)
            if r.startswith(("artifacts/", "evidence/")) and Path(r).name != ".gitkeep"]
    if not readme.is_file():
        problems.append(f"{lab.id}: README.md is missing")
    elif not held and readme.read_text(encoding="utf-8", errors="replace").strip() == template.strip():
        problems.append(f"{lab.id}: nothing recorded: add a run, an artifact or the written account")
    try:
        for run in evidence.runs(lab):
            for stream in ("stdout", "stderr"):
                output = lab.folder / "evidence" / Path(run[stream]["file"]).name
                if output.is_symlink() or not output.is_file() or sha256(output.read_bytes()) != run[stream]["sha256"]:
                    problems.append(f"{lab.id}: evidence/{output.name} does not match its recorded hash")
    except (ValueError, KeyError, TypeError):
        problems.append(f"{lab.id}: evidence/runs.jsonl cannot be read")
    size = sum(path.stat().st_size for _, path in _contents(lab) if not path.is_symlink())
    if size > LIMIT:
        problems.append(f"{lab.id}: the lab folder is over 5 MB")
    return problems


def _in_place_paths(repo, lab):
    """Public files an in-place lab points at that name paths from a machine."""
    commit, roots = lab.data["base"]["commit"], _machine_roots(repo, lab)
    listed = repo.git("ls-tree", "-r", "-z", "--name-only", commit, "--", *lab.data.get("paths", []))
    return [f"{lab.id}: {path} contains a machine path (public before it was indexed)"
            for path in listed.split("\0") if path and _has_machine_path(repo.file_at(commit, path) or b"", roots)]


def _file_list(changes):
    return registers.text(["path", "change", "sha256", "base_sha256"],
                          [{"path": c.path, "change": c.status, "sha256": c.sha256, "base_sha256": c.base_sha256}
                           for c in changes])


def _patch(repo, lab):
    """Every difference from the base commit. The same files always give the same bytes."""
    start = repo.git("rev-parse", f"{lab.data['base']['commit']}^{{tree}}").strip()
    final = working._tree_with(repo, working.base_tree(repo, lab), working.stored_files(lab))
    # diff-tree ignores personal diff settings; the rest pins what could still vary.
    done = repo.run("-c", "core.compression=6", "diff-tree", "-r", "-p", "--binary", "--full-index", "--no-renames",
                    "--no-textconv", "--no-ext-diff", "--diff-algorithm=myers", "--indent-heuristic", start, final)
    if done.returncode:
        raise Refused("could not write the patch")
    return done.stdout


def _derived_mismatches(repo, lab):
    """files.csv and changes.patch must be what publishing makes from files/."""
    expected = {"files.csv": _file_list(working.lab_changes(repo, lab)).encode("utf-8", errors="surrogateescape")}
    if lab.data["kind"] == "changes":
        expected["changes.patch"] = _patch(repo, lab)
    problems = []
    for name in ("files.csv", "changes.patch"):
        path = lab.folder / name
        present = path.read_bytes() if path.is_file() and not path.is_symlink() else None
        if present != expected.get(name):
            problems.append(f"{lab.id}: {name} does not match the lab's files; it must be made by lab publish")
    return problems


def _on_branch_point(repo, lab):
    """Whether this lab was already published where this branch left main."""
    done = repo.run("merge-base", "HEAD", _main(repo))
    return not done.returncode and \
        repo.file_at(done.stdout.decode().strip(), f"labs/{lab.id}/{RECORD}") is not None


def _verify(repo, lab):
    """A published lab must be exactly what was published, plus new notes."""
    try:
        listed = json.loads((lab.folder / RECORD).read_text(encoding="utf-8"))["files"]
        listed = dict(listed.items())
    except UNREADABLE:
        return [f"{lab.id}: {RECORD} cannot be read"]
    problems, present = [], dict(_contents(lab))
    for relative, digest in listed.items():
        path = present.get(relative)
        if path is None:
            problems.append(f"{lab.id}: {relative} is missing")
        elif path.is_symlink() or sha256(path.read_bytes()) != digest:
            problems.append(f"{lab.id}: {relative} changed after publication")
    problems += [f"{lab.id}: {relative} was added after publication; only notes/ may grow"
                 for relative in present
                 if relative not in listed and relative != RECORD and not relative.startswith("notes/")]
    if not repo.on_main(lab.data["base"]["commit"]):
        problems.append(f"{lab.id}: base {lab.data['base']['commit'][:12]} is not on {_main(repo)}")
    return problems


def _against_main(repo):
    """What main already holds must still be here, unchanged.

    Compared at the point this branch left main, so a branch that is merely
    behind is not failed for labs it has never had.
    """
    done = repo.run("merge-base", "HEAD", _main(repo))
    if done.returncode:
        return []  # unrelated histories: each published base then fails on its own
    anchor = done.stdout.decode().strip()
    listed = repo.git("ls-tree", "-r", "-z", "--name-only", anchor, "--", "labs").split("\0")
    published = {path.split("/")[1] for path in listed if path.count("/") == 2 and path.endswith("/" + RECORD)}
    problems = []
    for path in listed:
        parts = path.split("/")
        fixed = len(parts) > 2 and parts[1] in published and (parts[2:] == [RECORD] or parts[2] == "notes")
        if not fixed and path != status.STATUS:
            continue
        then = repo.file_at(anchor, path)
        local = repo.root / path
        now = local.read_bytes() if local.is_file() and not local.is_symlink() else None
        if path == status.STATUS:
            if now is None or not now.startswith(then):
                problems.append(f"{path}: rows already on main were changed; status.csv only grows")
        elif now != then:
            problems.append(f"{path} differs from main; a published lab does not change")
    return problems


def _check_lab(repo, lab, named):
    """(failures, warnings) for one lab."""
    failures, warnings = _integrity(repo, lab), []
    if _published(lab):
        failures += _verify(repo, lab)
        if not _on_branch_point(repo, lab):
            # Frozen on this branch and not yet on main: it must pass everything publishing asks.
            failures += _blockers(repo, lab) + _derived_mismatches(repo, lab)
    else:
        failures += [f"{lab.id}: {name} was not made by publishing; remove it"
                     for name in DERIVED[1:] if (lab.folder / name).exists()]
        blockers = _blockers(repo, lab)
        if named:
            failures += blockers
        else:
            warnings += [f"not ready to publish: {blocker}" for blocker in blockers]
    warnings += _earlier_runs(repo, lab)
    if lab.data["kind"] == "in-place" and repo.on_main(lab.data["base"]["commit"]):
        warnings += _in_place_paths(repo, lab)
    return failures, warnings


def problems(repo, lab_id=None):
    """(failures, warnings). Writes nothing. A lab that cannot be read is a failure, not a stop."""
    if not repo.has_main():
        raise Refused(f"{_main(repo)} is not here; fetch it first")
    failures, warnings = [], []
    for name in [lab_id] if lab_id else labs.names(repo):
        try:
            found = _check_lab(repo, labs.load(repo, name), bool(lab_id))
            failures += found[0]
            warnings += found[1]
        except Refused as refusal:
            failures.append(f"{name}: {refusal}")
        except UNREADABLE as error:
            failures.append(f"{name}: cannot be checked ({type(error).__name__}); a file in it is malformed")
    failures += _against_main(repo)
    try:
        tables = status.build(repo)
        anything = bool(labs.names(repo))
        for name, text in tables.items():
            path = repo.root / "labs" / name
            if (anything or path.is_file()) and (not path.is_file() or path.read_text(encoding="utf-8") != text):
                failures.append(f"labs/{name} is stale; run: record.py lab index")
    except (Refused, *UNREADABLE) as error:
        failures.append(f"the lab tables cannot be checked: {error}")
    return failures, warnings


def frozen_problems(repo, lab):
    """Read-only gate for selecting one frozen record on the Babb Home site."""
    if not _published(lab):
        return [f"{lab.id}: lab publish has not frozen this record"], []
    return _check_lab(repo, lab, True)


def publish(repo, lab, date):
    """Check, then write files.csv, changes.patch and published.json. Returns warnings."""
    if _published(lab):
        raise Refused(f"{lab.id} is already published")
    try:
        calendar.fromisoformat(date)
    except ValueError:
        raise Refused(f"date must be YYYY-MM-DD, not '{date}'")
    refused = _blockers(repo, lab) + _integrity(repo, lab)
    if refused:
        raise Refused("cannot publish:\n  " + "\n  ".join(refused))
    for name in DERIVED[1:]:
        (lab.folder / name).unlink(missing_ok=True)  # replaced, never written through
    (lab.folder / "files.csv").write_bytes(
        _file_list(working.lab_changes(repo, lab)).encode("utf-8", errors="surrogateescape"))
    if lab.data["kind"] == "changes":
        (lab.folder / "changes.patch").write_bytes(_patch(repo, lab))
    record = {"date": date, "files": {relative: sha256(path.read_bytes())
                                      for relative, path in sorted(_contents(lab)) if relative != RECORD}}
    (lab.folder / RECORD).write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    status.write_index(repo)
    warnings = _earlier_runs(repo, lab)
    if lab.data["kind"] == "in-place":
        warnings += _in_place_paths(repo, lab)
    return warnings
