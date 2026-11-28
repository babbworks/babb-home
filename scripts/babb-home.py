#!/usr/bin/env python3
"""Edit Babb Home product and standard sections and their Elsewhere links."""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "_data" / "catalog.yml"
ELSEWHERE = ROOT / "_data" / "elsewhere.json"
SECTION_NAMES = {
    "start": "Start", "design": "Design", "handbook": "Handbook", "notes": "Notes",
    "code": "Code", "docs": "Docs", "specification": "Specification", "spec": "Specification",
    "implementations": "Implementations", "implementation": "Implementations",
}
ELSEWHERE_SCOPES = ["common", *SECTION_NAMES]


def catalog_entries():
    entries, current = [], None
    for line in CATALOG.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^  - id: ([a-z0-9-]+)\s*$", line)
        if match:
            if current:
                entries.append(current)
            current = {"id": match.group(1)}
            continue
        if current:
            match = re.match(r"^    ([a-z_]+):\s*(.*?)\s*$", line)
            if match:
                value = match.group(2).strip()
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                current[match.group(1)] = value
    if current:
        entries.append(current)
    return {entry["id"]: entry for entry in entries}


def sections_for(entry):
    if entry.get("id") == "stream":
        return ["start", "design", "handbook", "notes", "code", "docs", "specification"]
    if entry.get("family") == "product":
        return ["start", "design", "handbook", "notes", "code", "docs"]
    return ["start", "design", "specification", "implementations", "notes", "code", "docs"]


def load_links():
    if not ELSEWHERE.exists():
        return {}
    return json.loads(ELSEWHERE.read_text(encoding="utf-8"))


def save_links(data):
    ELSEWHERE.parent.mkdir(parents=True, exist_ok=True)
    temporary = ELSEWHERE.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(ELSEWHERE)


def valid_url(value, label):
    if not value:
        return ""
    if not re.fullmatch(r"https://[^\s]+", value):
        raise SystemExit(f"{label} must be an https:// URL")
    return value.rstrip("/")


def route_for(entry, section):
    section = "specification" if section == "spec" else "implementations" if section == "implementation" else section
    if section not in sections_for(entry):
        raise SystemExit(f"Unknown section '{section}' for {entry['id']}. Sections: {', '.join(sections_for(entry))}")
    if entry.get("section_pages", "true").lower() == "false":
        raise SystemExit(f"{entry['name']} has section pages disabled in the catalogue")
    if section == "start":
        route = entry["path"]
    elif section == "docs":
        route = entry.get("docs_path") or entry.get("docs_url") or entry.get("path", "").rstrip("/") + "/docs/"
    else:
        route = entry.get(f"{section}_path", "")
        if not route:
            route = entry.get("path", "").rstrip("/") + f"/{section}/"
    if not route or route.startswith("https://") or route.startswith("http://"):
        raise SystemExit(f"{entry['name']} {section} uses an external link; there is no local page to edit")
    path = (ROOT / route.strip("/"))
    if path.suffix != ".html":
        path = path / "index.html"
    return path


def scaffold(entry, section, path):
    name = SECTION_NAMES[section]
    layout = "stream" if entry["id"] == "stream" else "babb-narrative"
    description = f"{name} materials for {entry['name']}."
    frontmatter = ["---", f"layout: {layout}", f"title: {entry['name']} · {name} | Babb", f"description: {description}", f"catalog_id: {entry['id']}", f"catalog_section: {section}"]
    if entry["id"] == "stream":
        frontmatter.append(f"stream_heading: {name if section != 'start' else entry['name']}")
        body = f"""---
<div class=\"shell stream-section-content\"><section class=\"ptitle\"><div><div class=\"kicker\"><span class=\"k1\">Standard</span><span>{entry.get('status', 'In development')}</span></div><h1>{name if section != 'start' else entry['name']}</h1><p class=\"deck\">{description}</p></div></section></div>
"""
    else:
        body = f"""---
<div class=\"bn-wrap catalog-section-page\"><header class=\"ww-page-head\"><p class=\"bn-eyebrow\">{entry['name']} · {name}</p><h1>{entry['name']} {name}.</h1><p class=\"bn-deck\">{description}</p></header></div>
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(frontmatter) + "\n" + body, encoding="utf-8")


def command_sections(args, entries):
    if args.catalog_id:
        if args.catalog_id not in entries:
            raise SystemExit(f"Unknown catalogue id: {args.catalog_id}")
        selected = [entries[args.catalog_id]]
    else:
        selected = list(entries.values())
    for entry in selected:
        print(f"{entry['id']} · {entry.get('name', entry['id'])}")
        for section in sections_for(entry):
            try:
                path = route_for(entry, section)
            except SystemExit:
                continue
            state = "source" if path.exists() else "generated"
            print(f"  {section:16} {state:9} {path.relative_to(ROOT)}")


def command_section_open(args, entries):
    entry = entries.get(args.catalog_id)
    if not entry:
        raise SystemExit(f"Unknown catalogue id: {args.catalog_id}")
    section = "specification" if args.section == "spec" else "implementations" if args.section == "implementation" else args.section
    path = route_for(entry, section)
    if not path.exists():
        scaffold(entry, section, path)
        print(f"Created section source: {path.relative_to(ROOT)}")
    editor = os.environ.get("EDITOR")
    if not editor:
        print(path)
        return
    result = subprocess.run([*shlex.split(editor), str(path)], cwd=ROOT, check=False)
    raise SystemExit(result.returncode)


def command_elsewhere_set(args, entries):
    if args.catalog_id not in entries:
        raise SystemExit(f"Unknown catalogue id: {args.catalog_id}")
    data = load_links()
    item = data.setdefault(args.catalog_id, {"sections": {}})
    for key in ("repo", "website"):
        value = getattr(args, key)
        if value is not None:
            item[key] = valid_url(value, key) if value else ""
    for key in ("x", "instagram"):
        value = getattr(args, key)
        if value is not None:
            handle = value.strip().lstrip("@")
            if handle and not re.fullmatch(r"[A-Za-z0-9._]+", handle):
                raise SystemExit(f"{key} handle may contain letters, numbers, periods, and underscores")
            item[key] = handle
    item.setdefault("sections", {})
    save_links(data)
    print(f"Updated Elsewhere defaults for {args.catalog_id}")


def command_elsewhere_add(args, entries):
    entry = entries.get(args.catalog_id)
    if not entry:
        raise SystemExit(f"Unknown catalogue id: {args.catalog_id}")
    section = args.section if args.section == "common" else "specification" if args.section == "spec" else "implementations" if args.section == "implementation" else args.section
    if section != "common" and section not in sections_for(entry):
        raise SystemExit(f"Unknown section '{section}' for {args.catalog_id}")
    url = valid_url(args.url, "URL")
    label = (args.label or "").strip() or "Link"
    data = load_links()
    item = data.setdefault(args.catalog_id, {"sections": {}})
    items = item.setdefault("sections", {}).setdefault(section, [])
    key = args.key or re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    if any(link.get("key") == key for link in items):
        raise SystemExit(f"A {section} link with key '{key}' already exists")
    items.append({"key": key, "label": label, "url": url, "kind": args.kind})
    save_links(data)
    print(f"Added {label} to {args.catalog_id}/{section}")


def command_elsewhere_remove(args, entries):
    if args.catalog_id not in entries:
        raise SystemExit(f"Unknown catalogue id: {args.catalog_id}")
    section = args.section if args.section == "common" else "specification" if args.section == "spec" else "implementations" if args.section == "implementation" else args.section
    data = load_links()
    items = data.get(args.catalog_id, {}).get("sections", {}).get(section, [])
    remaining = [link for link in items if link.get("key") != args.key]
    if len(remaining) == len(items):
        raise SystemExit(f"No {args.key} link in {args.catalog_id}/{section}")
    data[args.catalog_id]["sections"][section] = remaining
    save_links(data)
    print(f"Removed {args.key} from {args.catalog_id}/{section}")


def command_elsewhere_show(args, entries):
    if args.catalog_id not in entries:
        raise SystemExit(f"Unknown catalogue id: {args.catalog_id}")
    item = load_links().get(args.catalog_id, {})
    entry = entries[args.catalog_id]
    print(f"{args.catalog_id} · {entry.get('name', args.catalog_id)}")
    print(f"  README:     {item.get('repo') or entry.get('code_url') or '(not set)'}")
    print(f"  Website:    {item.get('website') or entry.get('website_url') or entry.get('docs_url') or '(not set)'}")
    print(f"  X:          {item.get('x') or '(not set)'}")
    print(f"  Instagram:  {item.get('instagram') or '(not set)'}")
    for section, links in item.get("sections", {}).items():
        print(f"  {section}:")
        for link in links:
            print(f"    {link.get('key')}: {link.get('label')} · {link.get('url')}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    section = commands.add_parser("section", help="List or edit a product/standard section")
    section_commands = section.add_subparsers(dest="section_command", required=True)
    section_list = section_commands.add_parser("list"); section_list.add_argument("catalog_id", nargs="?")
    section_open = section_commands.add_parser("open"); section_open.add_argument("catalog_id"); section_open.add_argument("section", choices=SECTION_NAMES)
    elsewhere = commands.add_parser("elsewhere", help="Configure shared and section-specific links")
    elsewhere_commands = elsewhere.add_subparsers(dest="elsewhere_command", required=True)
    set_links = elsewhere_commands.add_parser("set"); set_links.add_argument("catalog_id"); set_links.add_argument("--repo"); set_links.add_argument("--website"); set_links.add_argument("--x"); set_links.add_argument("--instagram")
    add_link = elsewhere_commands.add_parser("add"); add_link.add_argument("catalog_id"); add_link.add_argument("section", choices=ELSEWHERE_SCOPES); add_link.add_argument("--label", default="Link"); add_link.add_argument("--url", required=True); add_link.add_argument("--kind", default="link", choices=["demo", "interactive", "video", "media", "link"]); add_link.add_argument("--key")
    remove_link = elsewhere_commands.add_parser("remove"); remove_link.add_argument("catalog_id"); remove_link.add_argument("section", choices=ELSEWHERE_SCOPES); remove_link.add_argument("key")
    show_links = elsewhere_commands.add_parser("show"); show_links.add_argument("catalog_id")
    args = parser.parse_args(); entries = catalog_entries()
    if args.command == "section":
        (command_sections if args.section_command == "list" else command_section_open)(args, entries)
    elif args.elsewhere_command == "set":
        command_elsewhere_set(args, entries)
    elif args.elsewhere_command == "add":
        command_elsewhere_add(args, entries)
    elif args.elsewhere_command == "remove":
        command_elsewhere_remove(args, entries)
    else:
        command_elsewhere_show(args, entries)


if __name__ == "__main__":
    main()
