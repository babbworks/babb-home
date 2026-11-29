"""Pull content from the repositories that own it, as listed in _data/sources.json.

A source repository is canonical; the files here are copies the website renders.
Copies are only taken from a checkout that is clean and level with the source's
default branch, so what the site shows is what the repository's links show.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = "_data/sources.json"
REVISIONS = "_data/source_revisions.json"


class Refused(Exception):
    """Something in a source that must not be copied, written through or run."""


def source_file(checkout, relative):
    """`relative` inside a resolved checkout, refusing any symbolic link on the way.

    A link in a source repository could otherwise pull a file from anywhere on
    this machine into the website.
    """
    path = checkout / relative
    if path.resolve() != path:
        raise Refused(f"will not follow a symbolic link: {Path(relative).as_posix()}")
    return path


def load(root=ROOT):
    path = Path(root) / CONFIG
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def checkout_path(source, override=None):
    chosen = override or os.environ.get(source["checkout_env"]) or source["checkout"]
    return Path(chosen).expanduser().resolve()


def source_path(source, destination):
    """The path in the source repository that a copy at `destination` comes from."""
    return next((item["from"] for item in source["files"] if item["to"] == destination), None)


def load_builder(relative, root=ROOT):
    """A builder derives site files from a source and offers build() and drift()."""
    path = Path(root) / relative
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _git(checkout, *args):
    return subprocess.run(["git", "-C", str(checkout), *args], capture_output=True, text=True)


def readiness_problems(source, checkout):
    """Why this checkout cannot stand for the source's default branch."""
    branch = source["branch"]
    current = _git(checkout, "branch", "--show-current").stdout.strip()
    problems = []
    if current != branch:
        problems.append(f"checkout is on {current or 'a detached commit'}, not {branch}")
    if _git(checkout, "status", "--porcelain", "--untracked-files=all").stdout.strip():
        problems.append("checkout has uncommitted changes")
    if _git(checkout, "fetch", "-q", "origin", branch).returncode != 0:
        problems.append(f"could not fetch origin/{branch}")
    elif _git(checkout, "rev-parse", "HEAD").stdout != _git(checkout, "rev-parse", f"origin/{branch}").stdout:
        problems.append(f"checkout is not at origin/{branch}")
    return problems


def _pairs(source, checkout, root):
    """(source file, copy) pairs, plus problems for anything required but absent."""
    pairs, extras, problems = [], [], []
    for item in source["files"]:
        origin, target = source_file(checkout, item["from"]), root / item["to"]
        if "match" in item and origin.is_dir():
            found = sorted(source_file(checkout, p.relative_to(checkout))
                           for p in origin.glob(item["match"]) if p.is_file() or p.is_symlink())
            pairs += [(p, target / p.name) for p in found]
            names = {p.name for p in found}
            extras += [p for p in sorted(target.glob(item["match"])) if p.name not in names]
        elif "match" not in item and origin.is_file():
            pairs.append((origin, target))
        elif not item.get("optional"):
            problems.append(f"missing source: {item['from']}")
    return pairs, extras, problems


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def drift(source, checkout, root=ROOT):
    """How the copies and built files differ from the source. Writes nothing."""
    root = Path(root)
    pairs, extras, problems = _pairs(source, checkout, root)
    for origin, copy in pairs:
        name = copy.relative_to(root).as_posix()
        if not copy.is_file():
            problems.append(f"missing copy: {name}")
        elif _digest(origin) != _digest(copy):
            problems.append(f"differs from source: {name}")
    problems += [f"extra copy with no source: {p.relative_to(root).as_posix()}" for p in extras]
    for builder in source.get("builders", []):
        problems += load_builder(builder, root).drift(checkout, root, source)
    return problems


def sync(source, checkout, root=ROOT):
    """Copy and build from the source; return whatever still differs."""
    root = Path(root)
    pairs, _, problems = _pairs(source, checkout, root)
    if problems:
        return problems
    for builder in source.get("builders", []):
        # A trial build, so that anything refused stops the sync before it writes.
        load_builder(builder, root).drift(checkout, root, source)
    for origin, copy in pairs:
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin, copy)
    print(f"Copied {len(pairs)} files")
    for builder in source.get("builders", []):
        load_builder(builder, root).build(checkout, root, source)
    return drift(source, checkout, root)


def record_revision(source_id, checkout, root=ROOT):
    path = Path(root) / REVISIONS
    revisions = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    revisions[source_id] = _git(checkout, "rev-parse", "HEAD").stdout.strip()
    path.write_text(json.dumps(revisions, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Recorded {source_id} revision {revisions[source_id][:12]}")


def main(argv=None, root=ROOT):
    catalog = load(root)
    parser = argparse.ArgumentParser(prog="babb-home sync", description="Pull a source repository's content into this site")
    parser.add_argument("source", choices=sorted(catalog))
    parser.add_argument("checkout", nargs="?", help="checkout to read (default: the source's environment variable or path)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="compare only; write nothing")
    mode.add_argument("--preview", action="store_true", help="copy unpublished work for a local preview")
    args = parser.parse_args(argv)
    source = catalog[args.source]
    checkout = checkout_path(source, args.checkout)

    def report(problems):
        for problem in problems:
            print(f"sync {args.source}: {problem}", file=sys.stderr)

    if not (checkout / ".git").exists():
        report([f"no checkout at {checkout} (set {source['checkout_env']} or pass the path)"])
        return 2
    if not args.preview:
        problems = readiness_problems(source, checkout)
        if problems:
            report(problems)
            return 1
    try:
        problems = drift(source, checkout, root) if args.check else sync(source, checkout, root)
    except Refused as refusal:
        problems = [str(refusal)]
    if problems:
        report(problems)
        return 1
    if args.preview:
        print(f"Preview of {checkout}: do not commit these copies; publish the source and sync again.")
    elif not args.check:
        record_revision(args.source, checkout, root)
    print(f"sync {args.source}: copies match the source")
    return 0
