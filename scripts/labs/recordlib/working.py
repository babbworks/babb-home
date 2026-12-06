"""A lab's base, its working folder and the changes it holds.

Git does the comparing: the base is a tree object, and what a working folder or
a lab's files differ by is the difference between that tree and another.
"""
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

from . import labs
from .repo import Refused, inside, sha256

KEPT = (".gitkeep",)
OWN_RECORDS = ("labs/",)


@dataclass(frozen=True)
class Change:
    path: str
    status: str  # new, changed or removed
    sha256: str
    base_sha256: str
    executable: bool


def work_path(lab):
    root = Path(os.environ.get("BABB_LAB_WORK") or "~/work").expanduser().resolve()
    repo_name = lab.folder.parent.parent.name
    return root / f"{repo_name}--lab--{lab.id}"


def state_hash(changes):
    lines = "".join(f"{c.path}\0{c.status}\0{c.sha256}\n" for c in sorted(changes, key=lambda c: c.path))
    return sha256(lines.encode("utf-8", errors="surrogateescape"))


def _blob(repo, object_id):
    done = repo.run("cat-file", "blob", object_id)
    if done.returncode:
        raise Refused(f"missing Git object {object_id}")
    return done.stdout


def _entry(repo, tree, path):
    """(mode, object id) of `path` in a tree, or None."""
    listed = repo.git("--literal-pathspecs", "ls-tree", "-z", tree, "--", path).split("\0")[0]
    if not listed:
        return None
    mode, kind, rest = listed.split(" ", 2)
    object_id, name = rest.split("\t", 1)
    return (mode, object_id) if kind == "blob" and name == path else None


def _tree_with(repo, tree, files):
    """`tree` with changes applied. `files` yields (path, data or None, executable)."""
    with tempfile.TemporaryDirectory() as temp:
        env = {"GIT_INDEX_FILE": str(Path(temp) / "index")}
        repo.git("read-tree", tree, env=env)
        for path, data, executable in files:
            if data is None:
                repo.git("update-index", "--force-remove", "--", path, env=env)
                continue
            object_id = repo.git("hash-object", "-w", "--stdin", "--no-filters", data=data).strip()
            mode = "100755" if executable else "100644"
            repo.git("update-index", "--add", "--replace", "--cacheinfo", f"{mode},{object_id},{path}", env=env)
        return repo.git("write-tree", env=env).strip()


def stored_files(lab):
    """(path, data or None, executable) for what the lab's folder holds."""
    root = inside(lab.folder, "files") if (lab.folder / "files").exists() else None
    if root:
        for current, folders, names in os.walk(root):
            for name in sorted(folders + names):
                item = Path(current) / name
                relative = item.relative_to(root).as_posix()
                if item.is_symlink():
                    raise Refused(f"{lab.id}/files/{relative} is a symbolic link")
                if item.is_file() and relative not in KEPT:
                    yield relative, item.read_bytes(), os.access(item, os.X_OK)
    for relative in lab.data.get("removed", []):
        yield relative, None, False


def base_tree(repo, lab, seen=()):
    """The tree a lab starts from: its base commit, with any parent labs applied."""
    base = lab.data["base"]
    tree = repo.git("rev-parse", "--verify", f"{repo.commit(base['commit'])}^{{tree}}").strip()
    parent_id = base.get("from")
    if parent_id and labs.LAB_ID.fullmatch(parent_id):
        if parent_id in seen or parent_id == lab.id:
            raise Refused(f"lab bases form a loop at {parent_id}")
        parent = labs.load(repo, parent_id)
        tree = _tree_with(repo, base_tree(repo, parent, (*seen, lab.id)), stored_files(parent))
    return tree


def _differences(repo, before, after):
    """Changes that turn tree `before` into tree `after`."""
    fields = repo.git("diff-tree", "-r", "-z", "--no-renames", before, after).split("\0")
    changes = []
    for meta, path in zip(fields[0::2], fields[1::2]):
        old_mode, new_mode, old_id, new_id, letter = meta.lstrip(":").split(" ")
        if new_mode == "120000":
            raise Refused(f"{path} is a symbolic link")
        if new_mode == "160000":
            raise Refused(f"{path} is a nested repository")
        if path.startswith(OWN_RECORDS):
            raise Refused(f"{path}: a lab cannot change labs/ or releases/")
        status = {"A": "new", "D": "removed"}.get(letter[0], "changed")
        changes.append(Change(
            path, status,
            "" if status == "removed" else sha256(_blob(repo, new_id)),
            "" if status == "new" else sha256(_blob(repo, old_id)),
            new_mode == "100755"))
    return sorted(changes, key=lambda c: c.path)


def lab_changes(repo, lab):
    """The changes recorded in the lab's folder."""
    tree = base_tree(repo, lab)
    return _differences(repo, tree, _tree_with(repo, tree, stored_files(lab)))


def working_changes(repo, tree, work):
    """What the working folder differs from `tree` by. Ignored files are left out."""
    with tempfile.TemporaryDirectory() as temp:
        env = {"GIT_INDEX_FILE": str(Path(temp) / "index")}
        repo.git("read-tree", tree, env=env, cwd=work)
        repo.git("add", "-A", env=env, cwd=work)
        after = repo.git("write-tree", env=env, cwd=work).strip()
    return _differences(repo, tree, after), after


def _marker(repo, work):
    return Path(repo.git("rev-parse", "--absolute-git-dir", cwd=work).strip()) / "lab-state"


def open_lab(repo, lab):
    """Create the working folder, or confirm the existing one holds nothing uncaptured."""
    tree, work = base_tree(repo, lab), work_path(lab)
    recorded = lab_changes(repo, lab)
    if work.exists():
        if not (work / ".git").is_file():
            raise Refused(f"{work} exists and is not a working folder")
        present, _ = working_changes(repo, tree, work)
        if state_hash(present) != state_hash(recorded):
            raise Refused(f"{work} has changes not captured in the lab; run lab save, or move it with `git worktree move`")
    else:
        listed = repo.git("worktree", "list", "--porcelain", "-z").split("\0")
        if f"worktree {work}" in listed:
            # Never discarded here: its index may hold work, on a drive that is away or in a folder that was moved.
            raise Refused(f"Git still lists a working folder at {work} that is not there. If you moved it, run "
                          f"`git worktree repair <new path>`; if it is gone, `git worktree remove --force {work}`")
        repo.git("worktree", "add", "--quiet", "--detach", str(work), lab.data["base"]["commit"])
        final = _tree_with(repo, tree, stored_files(lab))
        # Let Git write the files: it handles a folder becoming a file, and the reverse.
        repo.git("read-tree", "--reset", "-u", final, cwd=work)
        repo.git("reset", "--quiet", cwd=work)
    _marker(repo, work).write_text(state_hash(recorded))
    return work


def save_lab(repo, lab):
    """Make files/ and `removed` equal to the working folder's differences from the base."""
    from . import engage  # engage reads base trees from here
    if (lab.folder / "published.json").exists():
        raise Refused(f"{lab.id} is published and does not change; add a note or start a new lab")
    if lab.data["kind"] == "in-place":
        raise Refused(f"{lab.id} records work in place; there is nothing to save")
    work = work_path(lab)
    if not (work / ".git").is_file():
        raise Refused(f"no working folder; run: record.py lab open {lab.id}")
    marker = _marker(repo, work)
    if not marker.is_file() or marker.read_text() != state_hash(lab_changes(repo, lab)):
        raise Refused(f"{lab.id}/files was changed outside the working folder; nothing was written")
    tree = base_tree(repo, lab)
    changes, after = working_changes(repo, tree, work)
    files = inside(lab.folder, "files")
    fresh = Path(tempfile.mkdtemp(prefix=".files-", dir=lab.folder))
    try:
        (fresh / ".gitkeep").write_text("")
        for change in changes:
            if change.status != "removed":
                target = fresh / change.path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(_blob(repo, _entry(repo, after, change.path)[1]))
                target.chmod(0o755 if change.executable else 0o644)
        if files.exists():
            shutil.rmtree(files)
        fresh.rename(files)
    finally:
        if fresh.exists():
            shutil.rmtree(fresh)
    files.chmod(0o755)
    lab.data["removed"] = [c.path for c in changes if c.status == "removed"]
    lab.data["engages"] = engage.with_changed_files(lab.data["engages"], changes)
    labs.save(lab)
    marker.write_text(state_hash(changes))
    return changes
