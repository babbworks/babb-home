"""Publishing review for Lab artifacts.

Artifacts are copied to the website as they are, so a script in one runs on the
site. A file a browser could run is published only once its exact contents are
recorded under "reviewed_artifacts" in _data/sources.json:

    scripts/babb-home review stream                    what is waiting
    scripts/babb-home review stream --approve PATH...  record files you have read

A changed file has a new hash, so it waits for review again.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

import sources

ROOT = Path(__file__).resolve().parents[2]
RECORD = "reviewed_artifacts"
COMMAND = "scripts/babb-home review stream"
# Served as data and never run. Anything else is read before it is published.
INERT = {".csv", ".json", ".md", ".txt", ".png", ".jpg", ".jpeg", ".gif", ".webp"}


def refuse_links(lab_dir: Path):
    """A symbolic link would publish whatever it points to on this machine."""
    for path in sorted(lab_dir.rglob("*")):
        if path.is_symlink():
            raise sources.Refused("will not follow a symbolic link: "
                                  f"{path.relative_to(lab_dir.parent.parent).as_posix()}")


def artifact_files(lab_dir: Path) -> list:
    """The files of a Lab that are published exactly as they are."""
    folder = lab_dir / "artifacts"
    if not folder.is_dir():
        return []
    return [p for p in sorted(folder.iterdir()) if p.is_file() and p.name != ".gitkeep"]


def needs_review(path: Path, data: bytes) -> bool:
    # Front matter makes Jekyll render a file of any type, at any address.
    front_matter = data.removeprefix(b"\xef\xbb\xbf").startswith(b"---")
    return path.suffix.lower() not in INERT or front_matter


def pending(lab_dirs: list, reviewed: dict) -> list:
    """{"path", "file", "digest", "changed"} for each file still to be read."""
    waiting = []
    for lab_dir in lab_dirs:
        refuse_links(lab_dir)
        for file in artifact_files(lab_dir):
            data = file.read_bytes()
            path = file.relative_to(lab_dir.parent.parent).as_posix()
            digest = hashlib.sha256(data).hexdigest()
            if needs_review(file, data) and reviewed.get(path) != digest:
                waiting.append({"path": path, "file": file, "digest": digest,
                                "changed": path in reviewed})
    return waiting


def require(lab_dirs: list, reviewed: dict):
    """Refuse to publish while anything is waiting, naming all of it at once."""
    waiting = pending(lab_dirs, reviewed)
    if waiting:
        listed = "".join(f"\n  {w['path']}{' (changed since review)' if w['changed'] else ''}"
                         for w in waiting)
        raise sources.Refused(
            f"{len(waiting)} Lab artifact(s) would be published without review:{listed}\n"
            f"Run `{COMMAND}` to see them, read each one, then approve it.")


def summary(file: Path) -> str:
    """What to look for while reading a page. A guide, not a verdict."""
    text = file.read_bytes().decode("utf-8", errors="replace")
    page = BeautifulSoup(text, "html.parser")
    scripts = len(page.find_all("script"))
    handlers = sum(1 for tag in page.find_all(True) for name in tag.attrs
                   if name.lower().startswith("on"))
    found = (f"{len(text):,} characters, {scripts} script{'s' if scripts != 1 else ''}, "
             f"{handlers} inline handler{'s' if handlers != 1 else ''}")
    outside = sorted(set(re.findall(r"(?:https?:|wss?:)//[A-Za-z0-9.-]+", text)))
    if outside:
        found += "; outside addresses: " + ", ".join(outside)
    return found


def _lab_dirs(source: dict, checkout: Path) -> list:
    lab_root = source.get("lab_root", "labs")
    return [sources.source_file(checkout, f"{lab_root}/{lab_id}")
            for lab_id in source.get("labs", [])]


def main(argv=None, root=ROOT):
    config = Path(root) / sources.CONFIG
    catalog = sources.load(root)
    parser = argparse.ArgumentParser(
        prog="babb-home review", description="Read Lab artifacts before they are published")
    parser.add_argument("source", choices=sorted(k for k, v in catalog.items() if "labs" in v))
    parser.add_argument("--approve", nargs="+", metavar="PATH", default=[],
                        help="record these files, as they are now, as read")
    args = parser.parse_args(argv)
    source = catalog[args.source]
    checkout = sources.checkout_path(source)
    reviewed = source.get(RECORD, {})
    try:
        waiting = pending(_lab_dirs(source, checkout), reviewed)
    except sources.Refused as refusal:
        print(f"review {args.source}: {refusal}")
        return 2
    if args.approve:
        by_path = {w["path"]: w for w in waiting}
        unknown = [p for p in args.approve if p not in by_path]
        if unknown:
            print("Not waiting for review, so nothing was recorded: " + ", ".join(unknown))
            return 2
        source[RECORD] = dict(sorted({**reviewed, **{
            p: by_path[p]["digest"] for p in args.approve}}.items()))
        config.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Recorded {len(args.approve)} as read in {sources.CONFIG}")
        waiting = [w for w in waiting if w["path"] not in args.approve]
    if not waiting:
        print(f"review {args.source}: nothing waiting")
        return 0
    print(f"{len(waiting)} waiting. Read each file in {checkout}:\n")
    for item in waiting:
        state = "changed since review" if item["changed"] else "new"
        print(f"{item['path']}  [{state}]\n    {summary(item['file'])}")
    print(f"\nThen record the ones you have read:\n  {COMMAND} --approve "
          + " ".join(w["path"] for w in waiting))
    return 1
