#!/usr/bin/env python3
"""Create and manage portable Labs in any source registered by Babb Home."""
import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from recordlib.repo import Refused, Repo
from recordlib import labs, working, evidence, engage, status, publish


def sources():
    return json.loads((ROOT / "_data/sources.json").read_text())


def normalize_repo(value):
    value = value.strip().removesuffix(".git").lower()
    for prefix in ("https://github.com/", "http://github.com/", "git@github.com:"):
        if value.startswith(prefix):
            return "github.com/" + value[len(prefix):]
    if re.fullmatch(r"[^/]+/[^/]+", value):
        return "github.com/" + value
    return value


def project(key, override=None):
    entries = [(name, entry) for name, entry in sources().items()
               if entry.get("lab_collection", {}).get("id") == key]
    if len(entries) != 1:
        raise Refused(f"no unique Lab collection '{key}' in Babb Home _data/sources.json")
    source_key, entry = entries[0]
    if override:
        checkout = Path(override).expanduser().resolve()
    else:
        env = entry.get("checkout_env")
        checkout = Path(os.environ.get(env, entry.get("checkout", ""))).expanduser()
        if not checkout.is_absolute():
            checkout = (ROOT / checkout).resolve()
        else:
            checkout = checkout.resolve()
    if not (checkout / ".git").exists():
        raise Refused(f"source checkout for {key} is missing at {checkout}; pass --repo or set {entry.get('checkout_env')}")
    repo_url = entry.get("repository", "")
    remote = Repo(checkout).git("remote", "get-url", "origin").strip()
    if normalize_repo(repo_url) != normalize_repo(remote):
        raise Refused(f"{checkout} origin is {remote}, but Babb Home registers {repo_url}")
    return source_key, entry, Repo(checkout, main_ref=f"origin/{entry.get('branch', 'main')}", project_id=key)


def catalog_item(project_id):
    text = (ROOT / "_data/catalog.yml").read_text(encoding="utf-8")
    starts = list(re.finditer(r"(?m)^  - id: ([a-z0-9-]+)\s*$", text))
    for i, match in enumerate(starts):
        if match.group(1) == project_id:
            end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
            block = text[match.start():end]
            name = re.search(r"(?m)^    name: (.+)$", block)
            family = re.search(r"(?m)^    family: (product|standard|protocol)$", block)
            if not name or not family:
                raise Refused(f"catalogue entry {project_id} needs name and family")
            return text, match.start(), end, block, name.group(1).strip().strip('"'), family.group(1)
    raise Refused(f"{project_id} is not a Babb Home product or standard catalogue ID")


def add_project(args):
    text, start, end, block, catalog_name, family = catalog_item(args.id)
    if family not in ("product", "standard"):
        raise Refused(f"{args.id} is a {family} catalogue item; Labs collections are for products and standards")
    if args.kind != family:
        raise Refused(f"--kind {args.kind} does not match catalogue family {family}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args.id):
        raise Refused("collection id must be lowercase kebab-case")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repository):
        raise Refused("--repository must be a GitHub owner/repository slug")
    checkout = Path(args.repo).expanduser().resolve()
    if not (checkout / ".git").exists():
        raise Refused(f"not a Git checkout: {checkout}")
    remote = Repo(checkout).git("remote", "get-url", "origin").strip()
    if normalize_repo(remote) != normalize_repo(args.repository):
        raise Refused(f"{checkout} origin is {remote}, not {args.repository}")
    branch_ref = f"origin/{args.branch}"
    if Repo(checkout).run("rev-parse", "--verify", "--quiet", branch_ref).returncode:
        raise Refused(f"{branch_ref} is not available locally; fetch it before registering this checkout")
    remote_head = Repo(checkout).run("symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if not remote_head.returncode and remote_head.stdout.decode().strip() != branch_ref:
        raise Refused(f"origin's default branch is {remote_head.stdout.decode().strip()}, not {branch_ref}")

    data = sources()
    source_key = args.source_key
    matches = [key for key, entry in data.items()
               if normalize_repo(entry.get("repository", "")) == normalize_repo(args.repository)]
    if source_key:
        if source_key in data and source_key not in matches:
            raise Refused(f"source key {source_key} is already used by another repository")
    elif matches:
        source_key = matches[0]
    else:
        source_key = args.id if args.id not in data else f"{args.id}-labs"
        if source_key in data:
            raise Refused(f"source key {source_key} already exists; pass --source-key")
    entry = data.get(source_key, {
        "repository": args.repository,
        "branch": args.branch,
        "checkout_env": args.checkout_env,
        "checkout": str(Path(args.checkout).expanduser()),
        "files": [],
        "builders": [],
    })
    existing_collection = entry.get("lab_collection", {}).get("id")
    if existing_collection and existing_collection != args.id:
        raise Refused(f"source {source_key} already owns Lab collection {existing_collection}")
    entry["lab_root"] = entry.get("lab_root", "labs")
    entry.setdefault("labs", [])
    if "scripts/publishing/build-lab-pages.py" not in entry.setdefault("builders", []):
        entry["builders"].append("scripts/publishing/build-lab-pages.py")
    entry["lab_collection"] = {
        "id": args.id,
        "name": args.name or entry.get("lab_collection", {}).get("name") or catalog_name,
        "kind": args.kind, "summary": args.summary,
        "design_url": args.design_url, "legacy_root": "",
    }
    data[source_key] = entry
    source_path = ROOT / "_data/sources.json"
    source_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    labs_path = f"    labs_path: /labs/{args.id}/"
    new_block = block
    if re.search(r"(?m)^    labs_path:", new_block):
        new_block = re.sub(r"(?m)^    labs_path:.*$", labs_path, new_block)
    else:
        path_line = re.search(r"(?m)^    path:.*$", new_block)
        if path_line:
            new_block = new_block[:path_line.end()] + "\n" + labs_path + new_block[path_line.end():]
        else:
            new_block = new_block[:new_block.find("\n")] + "\n" + labs_path + new_block[new_block.find("\n"):]
    (ROOT / "_data/catalog.yml").write_text(text[:start] + new_block + text[end:], encoding="utf-8")
    publishing = ROOT / "scripts/publishing"
    sys.path.insert(0, str(publishing))
    import sources as publishing_sources
    builder = publishing_sources.load_builder("scripts/publishing/build-lab-pages.py", ROOT)
    builder.build(checkout, ROOT, entry)
    print(f"Registered {args.id} Labs collection in {source_key}")


def register_lab(project_key, override, lab_id):
    source_key, entry, repo = project(project_key, override)
    lab = labs.load(repo, lab_id)
    if not (lab.folder / "published.json").is_file():
        raise Refused(f"{lab_id} is still open; publish and freeze it before selecting it for Babb Home")
    failures, _warnings = publish.frozen_problems(repo, lab)
    if failures:
        raise Refused("cannot select this Lab for Babb Home:\n  " + "\n  ".join(failures))
    data = sources()
    source = data[source_key]
    selected = source.setdefault("labs", [])
    if lab_id not in selected:
        selected.append(lab_id)
        (ROOT / "_data/sources.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Selected {lab_id} for Babb Home; next run: scripts/babb-home sync {source_key}")


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", help="lab_collection id registered by Babb Home")
    p.add_argument("--repo", help="source checkout override (still checked against its registered origin)")
    sub = p.add_subparsers(dest="area", required=True)
    lp = sub.add_parser("lab").add_subparsers(dest="action", required=True)
    n = lp.add_parser("new"); n.add_argument("title"); n.add_argument("--question", required=True); n.add_argument("--author", default="codex"); n.add_argument("--base"); n.add_argument("--date", default=date.today().isoformat()); n.add_argument("--in-place", action="append", default=[])
    for action in ("open", "save", "check", "publish", "register"):
        q = lp.add_parser(action); q.add_argument("id")
        if action == "publish": q.add_argument("--date", default=date.today().isoformat())
    e = lp.add_parser("engage"); e.add_argument("id"); e.add_argument("ref"); e.add_argument("--how", choices=engage.HOW, required=True)
    t = lp.add_parser("test"); t.add_argument("id"); t.add_argument("--by", required=True); t.add_argument("command", nargs=argparse.REMAINDER)
    no = lp.add_parser("note"); no.add_argument("id"); no.add_argument("text"); no.add_argument("--by", required=True)
    at = lp.add_parser("attach"); at.add_argument("id"); at.add_argument("path"); at.add_argument("--kind", choices=("artifact", "evidence"), default="artifact")
    st = lp.add_parser("status"); st.add_argument("id"); st.add_argument("value", choices=status.STATUSES); st.add_argument("--by", required=True); st.add_argument("--learned", default=""); st.add_argument("--date", default=date.today().isoformat())
    lp.add_parser("index")
    lp.add_parser("list")
    pp = sub.add_parser("project").add_subparsers(dest="project_action", required=True)
    pp.add_parser("list")
    add = pp.add_parser("add", help="register a product or standard's Lab collection")
    add.add_argument("--id", required=True); add.add_argument("--repo", required=True)
    add.add_argument("--repository", required=True); add.add_argument("--branch", required=True)
    add.add_argument("--checkout-env", required=True); add.add_argument("--checkout", required=True)
    add.add_argument("--kind", choices=("product", "standard"), required=True)
    add.add_argument("--name"); add.add_argument("--summary", required=True)
    add.add_argument("--design-url", required=True); add.add_argument("--source-key")
    return p


def main():
    args = parser().parse_args()
    if args.area == "project":
        if args.project_action == "list":
            for key, entry in sources().items():
                collection = entry.get("lab_collection")
                if collection:
                    print(f"{collection['id']}\t{collection.get('kind', '')}\t{key}\t{entry.get('repository', '')}")
            return 0
        add_project(args)
        return 0
    if not args.project:
        raise Refused("give --project <lab_collection id> (see scripts/labs/README.md)")
    _, _, repo = project(args.project, args.repo)
    if args.area != "lab":
        raise Refused("unknown operation")
    if args.action == "new":
        lab = labs.create(repo, args.title, args.question, args.author, args.base, args.date, args.in_place)
        work = working.open_lab(repo, lab)
        print(f"Created {lab.id}\nLab record: {lab.folder}\nWorking copy: {work}\nStart by reading {lab.folder / 'AGENTS.md'}")
    elif args.action == "list":
        for lab in labs.all_labs(repo): print(f"{lab.id}\t{lab.data['title']}")
    elif args.action == "index":
        status.write_index(repo); print("Updated labs/labs.csv and labs/engagements.csv")
    elif args.action == "open": print(working.open_lab(repo, labs.load(repo, args.id)))
    elif args.action == "save":
        lab = labs.load(repo, args.id); working.save_lab(repo, lab); print(f"Saved {lab.id}/files")
    elif args.action == "engage": engage.add(repo, labs.load(repo, args.id), args.ref, args.how); print("Engagement recorded")
    elif args.action == "test":
        cmd = args.command[1:] if args.command and args.command[0] == "--" else args.command
        run = evidence.run(repo, labs.load(repo, args.id), cmd, args.by); print(json.dumps(run, indent=2))
    elif args.action == "note": print(evidence.note(repo, labs.load(repo, args.id), args.text, args.by))
    elif args.action == "attach": print(evidence.attach(labs.load(repo, args.id), args.path, args.kind))
    elif args.action == "status": status.append(repo, args.id, args.value, args.by, args.date, args.learned); print("Status appended")
    elif args.action == "check":
        failures, warnings = publish.problems(repo, args.id)
        for warning in warnings: print(f"warning: {warning}")
        for failure in failures: print(f"error: {failure}")
        print("Check passed" if not failures else "Check failed")
        return bool(failures)
    elif args.action == "publish":
        warnings = publish.publish(repo, labs.load(repo, args.id), args.date)
        for warning in warnings: print(f"warning: {warning}")
        print(f"Published record frozen: {args.id}")
    elif args.action == "register": register_lab(args.project, args.repo, args.id)
    return 0

if __name__ == "__main__":
    try: raise SystemExit(main())
    except Refused as error: print(f"refused: {error}", file=sys.stderr); raise SystemExit(2)
