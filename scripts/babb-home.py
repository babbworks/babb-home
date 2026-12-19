#!/usr/bin/env python3
"""Edit Babb Home product and standard sections and their Elsewhere links."""
import argparse
import html
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "publishing"))
import sources  # noqa: E402
import handbook as handbook_support  # noqa: E402
import spec_update  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "_data" / "catalog.yml"
ELSEWHERE = ROOT / "_data" / "elsewhere.json"
SCHEMA = ROOT / "_data" / "start_schema.json"
BANNER = "→ agent guidance: run `scripts/babb-home brief <id> [start|design|handbook]` for files, rules and current state before authoring"
SECTION_NAMES = {
    "start": "Start", "design": "Design", "handbook": "Handbook", "visuals": "Visuals", "notes": "Notes",
    "code": "Code", "docs": "Docs", "specification": "Specification", "spec": "Specification",
    "implementations": "Implementations", "implementation": "Implementations", "labs": "Labs",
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


def status_state(status):
    # Mirrors _includes/status-state.html.
    status = status.lower().strip()
    if status.startswith(("in use", "published")):
        return "in-use"
    if any(term in status for term in ("unreleased", "research", "draft", "not started")):
        return "research"
    if any(term in status for term in ("development", "progress", "working", "under way", "design", "beta", "alpha", "active", "early")):
        return "developing"
    return "stable"


def status_dots(entry):
    route = entry.get("path", "")
    family = "standard" if route.startswith("/standards/") else entry.get("family", "product")
    dots = ["blue" if family in {"standard", "protocol"} else "green"]
    second = {"research": "red", "developing": "yellow"}.get(status_state(entry.get("status", "")))
    return dots + [second] if second else dots


def status_label(entry):
    return entry.get("status", "").split("·", 1)[0].strip()


def command_status(args, entries):
    entry = entries.get(args.catalog_id)
    if not entry:
        raise SystemExit(f"Unknown catalogue id: {args.catalog_id}")
    if args.status_action == "set":
        lines = CATALOG.read_text(encoding="utf-8").splitlines()
        start = lines.index(f"  - id: {args.catalog_id}")
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("  - id: ")), len(lines))
        status_line = next((i for i in range(start + 1, end) if lines[i].startswith("    status:")), None)
        value = json.dumps(args.value, ensure_ascii=False)
        if status_line is None:
            lines.insert(start + 1, f"    status: {value}")
        else:
            lines[status_line] = f"    status: {value}"
        CATALOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
        entry["status"] = args.value
    print(f"{entry['id']} · {entry.get('name', entry['id'])}")
    print(f"  Section label: {status_label(entry)}")
    print(f"  Navigation dots: {' → '.join(status_dots(entry))}")
    print(f"  Catalogue status: {entry.get('status', '(not set)')}")


def sections_for(entry):
    # Mirrors _includes/catalog-section-nav.html and _plugins/generate_catalog_sections.rb.
    if entry.get("section_pages", "true").lower() == "false":
        return ["start"]
    sections = ["start", "design", "handbook", "notes", "code", "docs", "specification"]
    if entry.get("id") == "stream":
        sections.insert(sections.index("notes"), "visuals")
    if entry.get("implementations_path"):
        sections.append("implementations")
    sections.append("labs")
    if entry.get("sections"):
        # Light sections list their tabs explicitly; Start is always kept.
        wanted = {s.strip() for s in entry["sections"].split(",")}
        sections = [s for s in sections if s == "start" or s in wanted]
    return sections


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


def canonical_section(name):
    return {"spec": "specification", "implementation": "implementations"}.get(name, name)


def route_for(entry, section):
    section = canonical_section(section)
    if section not in sections_for(entry):
        raise SystemExit(f"Unknown section '{section}' for {entry['id']}. Sections: {', '.join(sections_for(entry))}")
    if section == "start":
        route = entry["path"]
    else:
        route = entry.get(f"{section}_path") or entry["path"].rstrip("/") + f"/{section}/"
    if route.startswith(("https://", "http://")):
        raise SystemExit(f"{entry['name']} {section} uses an external link; there is no local page to edit")
    path = ROOT / route.strip("/")
    if path.suffix != ".html":
        path = path / "index.html"
    return path


def use_section_layout(catalog_id):
    lines = CATALOG.read_text(encoding="utf-8").split("\n")
    start = lines.index(f"  - id: {catalog_id}")
    for line in lines[start + 1:]:
        if line.startswith("  - id: "):
            break
        if line.startswith("    section_layout:"):
            return False
    lines.insert(start + 1, "    section_layout: catalog-section")
    CATALOG.write_text("\n".join(lines), encoding="utf-8")
    return True


def start_blocks(entry):
    name = html.escape(entry["name"])
    family = entry.get("family", "product")
    summary = html.escape(entry.get("summary", "TODO: one sentence"))
    repo = html.escape(entry.get("code_url", "TODO: repository URL"))
    parent = "products" if family == "product" else "standards"
    parent_label = "Products" if family == "product" else "Standards and Protocols"

    def section(block, heading, body):
        return f'''  <section class="ssec" id="block-{block}" aria-labelledby="{block}-h">
    <header>
      <h2 id="{block}-h">{heading}</h2>
      <p class="lede">TODO: one or two sentences from the source.</p>
    </header>
{body}
  </section>'''

    row = '        <div class="row"><span class="k">TODO</span><span class="v">TODO</span></div>'
    card = '      <article class="card"><span class="code">TODO</span><h3>TODO</h3><p>TODO</p></article>'
    column = lambda title, link: f'''      <div class="col">
        <h4>{title}</h4>
{row}
        <div class="col-footer"><a href="{repo}">{link}</a></div>
      </div>'''
    return {
        "hero": f'''  <section class="ptitle" id="block-hero">
    <div>
      <div class="kicker">{{% include catalog-kicker.html catalog_id="{entry['id']}" %}}</div>
      <h1>{name}<span class="punct">.</span></h1>
      <p class="deck"><b>{summary}</b></p>
      <div class="bn-meta"><span class="bn-chip">TODO: concrete fact</span></div>
      <div class="bn-actions">
        <a class="bn-button bn-button-primary" href="TODO">TODO: main artefact</a>
        <a class="bn-button" href="{repo}">Open on GitHub</a>
      </div>
    </div>
    <figure class="specimen">
      <span class="ent">TODO: a real code citation, or replace with an img</span>
      <figcaption>TODO: where the specimen comes from.</figcaption>
    </figure>
  </section>''',
        "differentiation": section("differentiation", "TODO: the claim that sets it apart.", '''    <figure class="anatomy">
      <div class="line"><span>TODO</span><span>TODO</span></div>
      <div class="legend">
        <div><b>TODO</b>TODO</div>
        <div><b>TODO</b>TODO</div>
      </div>
    </figure>'''),
        "overview": section("overview", "TODO: what it is made of.", f'''    <div class="spec spec-single">
      <div class="col">
        <h4>TODO: table title</h4>
{row}
      </div>
    </div>'''),
        "framing": section("framing", "TODO: the frame to understand it by.", f'''    <div class="typed-cards">
{card}
{card}
    </div>'''),
        "builtness": section("builtness", "TODO: where it stands.", f'''    <div class="spec">
{column("Built", "TODO: built index")}
{column("Developing", "TODO: developing index")}
    </div>'''),
        "reading": section("reading", "Where to read next.", f'''    <div class="proof-grid">
      <a class="pcard" data-post-type="TODO" href="TODO">
        <span class="kind">TODO: post type</span><h4>TODO</h4><p>TODO</p>
        <span class="meta"><span>TODO: file path</span></span>
      </a>
    </div>
    <p class="back"><a href="{{{{ '/{parent}/' | relative_url }}}}">Back to {parent_label}</a></p>'''),
    }


def scaffold_start(entry, path):
    templates = start_blocks(entry)
    blocks = []
    for block in sorted(load_schema()["blocks"], key=lambda b: b["order"]):
        tag = "required" if block["required"] else "optional: delete if it does not fit"
        blocks.append(f"  <!-- BLOCK: {block['id']} ({tag}). scripts/babb-home brief --block {block['id']} -->\n{templates[block['id']]}")
    family = entry.get("family", "product")
    nav = "products" if family == "product" else "standards"
    text = "\n".join(["---", "layout: catalog-section", f"title: {entry['name']}", f"nav_active: {nav}",
                      f"catalog_id: {entry['id']}", "catalog_section: start", "---",
                      "<!-- Start page. Schema: _data/start_schema.json. Replace every TODO before publishing. -->",
                      '<div class="shell section-start">', "", "\n\n".join(blocks), "", "</div>", ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def scaffold(entry, section, path):
    if section == "start":
        scaffold_start(entry, path)
        if use_section_layout(entry["id"]):
            print(f"Set section_layout: catalog-section for {entry['id']} in _data/catalog.yml")
        return
    name = "Spec" if section == "specification" else SECTION_NAMES[section]
    universal = entry.get("section_layout") == "catalog-section" or section == "labs"
    frontmatter = ["---", f"layout: {'catalog-section' if universal else 'babb-narrative'}",
                   f"title: {entry['name']} · {name}", f"description: {name} materials for {entry['name']}.",
                   f"catalog_id: {entry['id']}", f"catalog_section: {section}", f"section_heading: {name}", "---"]
    body = "{% include section-placeholder.html %}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(frontmatter) + "\n" + body + "\n", encoding="utf-8")


def command_start_scaffold(args, entries):
    entry = entries.get(args.catalog_id)
    if not entry:
        raise SystemExit(f"Unknown catalogue id: {args.catalog_id}")
    if entry.get("section_pages", "true").lower() == "false":
        raise SystemExit(f"{entry['name']} has section pages disabled in the catalogue")
    path = route_for(entry, "start")
    if path.exists() and not args.replace:
        raise SystemExit(f"{path.relative_to(ROOT)} exists. Commit it, then rerun with --replace to overwrite.")
    scaffold(entry, "start", path)
    print(f"Wrote Start skeleton: {path.relative_to(ROOT)}")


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
    section = canonical_section(args.section)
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


def load_design(catalog_id=None):
    schema = json.loads((ROOT / "_data" / "design_schema.json").read_text(encoding="utf-8"))
    if not catalog_id:
        return schema, None
    path = ROOT / "_data" / "design" / f"{catalog_id}.json"
    if not re.fullmatch(r"[a-z0-9-]+", catalog_id) or not path.exists():
        raise SystemExit(f"No Design index at _data/design/{catalog_id}.json")
    return schema, json.loads(path.read_text(encoding="utf-8"))


def command_design_guide(catalog_id):
    schema, index = load_design(catalog_id)
    origin = sources.load(ROOT).get(catalog_id)
    print("BABB-HOME · Standards Design page")
    if origin:
        checkout = sources.checkout_path(origin)
        print(f"Files, owned by {origin['repository']} (checkout: {checkout}):")
        for item in origin["files"]:
            print(f"  edit      {item['from']}{'/' + item['match'] if 'match' in item else ''}")
        print(f"  Copies in this repository are generated: never edit them. Commit and push in the")
        print(f"  source, then run: scripts/babb-home sync {catalog_id}")
        print(f"  page      standards/{catalog_id}/design/index.html")
    else:
        print("Files:")
        for name, path in schema["files"].items():
            print(f"  {name:9} {path}")
        configured = sources.load(ROOT)
        if configured and not catalog_id:
            print(f"  Standards with a source repository ({', '.join(sorted(configured))}) are edited there;")
            print("  their files here are copies. See: scripts/babb-home brief <id> design")
    for title, key in (("Section anatomy", "anatomy"), ("Authoring", "authoring"), ("Voice", "voice")):
        print(f"\n{title}:")
        for line in schema[key]:
            print(f"  · {line}")
    for title, key in (("Versions", "versions"), ("States", "states")):
        print(f"\n{title} (only the owner changes one):")
        for value, (label, meaning) in schema[key].items():
            print(f"  {value:9} {label:14} {meaning}")
    print(f"\nBasis:\n  {schema['basis']}")
    print(f"\nElements ({', '.join(schema['elements']['kinds'])}):")
    for line in schema["elements"]["rules"]:
        print(f"  · {line}")
    print("\nReview procedure (manual, owner with an agent):")
    for number, line in enumerate(schema["review"], 1):
        print(f"  {number}. {line}")
    if not index:
        print("\n  For a standard's index: scripts/babb-home brief <id> design")
        return
    print(f"\nINDEX · {catalog_id} · {index['repo']} · current version {index['current']}")
    for version in index["versions"]:
        print(f"\n  {version['label']} bundle")
        for document in version["documents"]:
            print(f"    {document['role']:10} {document['path']}")
    for s in index["sections"]:
        published = "published" if s["published"] else "unpublished"
        review = f"reviewed {s['reviewed']} against {s['commit']}" if s["reviewed"] else "not yet reviewed"
        labels = f"version {s['version'] or 'none'}, state {s['state'] or 'none'}"
        basis = "owner's call" if s["basis"].get("owner") else f"{s['basis']['source']}: \"{s['basis']['quote']}\""
        print(f"\n  {s['id']}  [{labels}]  {published} · {review}")
        print(f"    {s['title']}")
        path = ROOT / "_design" / catalog_id / f"{s['id']}.md"
        shown = f"{sources.source_path(origin, f'_design/{catalog_id}')}/{s['id']}.md" if origin else path.relative_to(ROOT)
        print(f"    file: {shown}")
        print(f"    basis: {basis}")
        for source in s["sources"]:
            print(f"    source: {source}")
        for element in section_elements(path):
            print(f"    element: {element}")


def section_elements(path):
    if not path.exists():
        return []
    found, in_questions, lines = [], False, path.read_text(encoding="utf-8").split("\n")
    for number, line in enumerate(lines):
        if line.startswith("### "):
            in_questions = line[4:].strip().lower() == "open questions"
        following = lines[number + 1] if number + 1 < len(lines) else ""
        if in_questions and line.startswith("#### "):
            found.append(f"question · {line[5:].strip()}" + "".join(f" · {k} {v}" for k, v in re.findall(r'data-(state|issue|notes|from)="([^"]*)"', following)))
        elif line.startswith("{:") and "data-kind=" in line:
            values = dict(re.findall(r'data-([a-z]+)="([^"]*)"', line))
            anchor = re.search(r"#([\w-]+)", line)
            extra = "".join(f" · {k} {values[k]}" for k in ("from", "version", "state", "issue", "notes") if k in values)
            found.append(f"{values['kind']} · {anchor.group(1) if anchor else '?'} · {values.get('name', '?')}{extra}")
    return found


def source_file(checkout, relative):
    try:
        return sources.source_file(checkout, relative)
    except sources.Refused as refusal:
        raise SystemExit(str(refusal))


def command_design_scaffold(catalog_id, entries):
    entry = entries.get(catalog_id)
    if not entry:
        raise SystemExit(f"Unknown catalogue id: {catalog_id}")
    source = sources.load(ROOT).get(catalog_id)
    if source:
        # Sections are written where the standard is owned, never into the copies here.
        base = sources.checkout_path(source)
        index_path = source_file(base, sources.source_path(source, f"_data/design/{catalog_id}.json"))
        if not index_path.is_file():
            raise SystemExit(f"No Design index at {index_path} (set {source['checkout_env']})")
        index = json.loads(index_path.read_text(encoding="utf-8"))
        folder = source_file(base, sources.source_path(source, f"_design/{catalog_id}"))
    else:
        base = ROOT
        _, index = load_design(catalog_id)
        folder = ROOT / "_design" / catalog_id
    folder.mkdir(parents=True, exist_ok=True)
    for s in index["sections"]:
        path = folder / f"{s['id']}.md"
        if source:
            source_file(base, path.relative_to(base))
        if path.exists():
            continue
        path.write_text("---\n---\nTODO: in plain terms.\n{: .plain}\n\n### TODO: the argument\n\nTODO\n\n### Open questions\n\nTODO\n", encoding="utf-8")
        print(f"Created {path.relative_to(base)}" + (f" in {source['repository']}" if source else ""))
    page = route_for(entry, "design")
    if not page.exists():
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text("\n".join(["---", "layout: catalog-section", f"title: {entry['name']} · Design",
            f"catalog_id: {catalog_id}", "catalog_section: design", "---", "{% include design-page.html %}", ""]), encoding="utf-8")
        print(f"Created {page.relative_to(ROOT)}")
    if use_section_layout(catalog_id):
        print(f"Set section_layout: catalog-section for {catalog_id} in _data/catalog.yml")


def load_schema():
    if not SCHEMA.exists():
        raise SystemExit(f"Start-page schema not found at {SCHEMA.relative_to(ROOT)}")
    return json.loads(SCHEMA.read_text(encoding="utf-8"))


def source_state(catalog_id):
    """Lines saying where a section's content is owned and how current the copies are."""
    source = sources.load(ROOT).get(catalog_id)
    if not source:
        return [f"Content is edited in this repository (_data/, _design/, the pages under its path)."]
    checkout = sources.checkout_path(source)
    revisions = ROOT / sources.REVISIONS
    recorded = json.loads(revisions.read_text(encoding="utf-8")).get(catalog_id) if revisions.exists() else None
    lines = [f"Owned by {source['repository']} (checkout: {checkout}). Edit there; the files here are copies.",
             f"  copies taken from {recorded[:12]}" if recorded else "  copies have no recorded revision"]
    if (checkout / ".git").exists():
        def git(*args):
            return subprocess.run(["git", "-C", str(checkout), *args], capture_output=True, text=True).stdout.strip()
        changed = len(git("status", "--porcelain").splitlines())
        lines.append(f"  checkout is on {git('branch', '--show-current') or 'a detached commit'} at {git('rev-parse', 'HEAD')[:12]}, {changed} uncommitted")
    else:
        lines.append(f"  no checkout found (set {source['checkout_env']})")
    lines.append(f"  compare with the repository: scripts/babb-home sync {catalog_id} --check")
    return lines


def command_brief(args, entries):
    catalog_id, page = args.catalog_id, args.page
    if not catalog_id:
        if args.block:
            command_guide(argparse.Namespace(page="start", catalog_id=None, block=args.block))
            return
        print("BABB-HOME · brief")
        print("\n  brief <id> [start|design|handbook]   files, rules and current state before working on a section")
        print("  brief --block <block-id>    one Start-page block's contract")
        print("  sync <source> [--check]     pull content from the repository that owns it")
        print("  section list [id]           sections and their pages")
        sourced = sources.load(ROOT)
        if sourced:
            print("\nContent owned elsewhere:")
            for name, source in sorted(sourced.items()):
                print(f"  {name:12} {source['repository']} (checkout: {sources.checkout_path(source)})")
        return
    entry = entries.get(catalog_id)
    if not entry:
        raise SystemExit(f"Unknown catalogue id: {catalog_id}")
    print(f"BRIEF · {entry.get('name', catalog_id)} ({catalog_id}){' · ' + page if page else ''}")
    print(f"Status: {entry.get('status') or '(not set)'}")
    print("\n".join(source_state(catalog_id)))
    if page == 'handbook': print('Handbook narrative is maintained in this site; cited technical sources remain owned by the source repository.')
    if not page:
        print(f"Pages: {', '.join(sections_for(entry))}")
        print(f"\nRules for a page: scripts/babb-home brief {catalog_id} design  (or start or handbook)")
        return
    print()
    if getattr(args, "since", None):
        report = spec_update.build_report(ROOT, catalog_id, args.since, "HEAD")
        print(spec_update.render_markdown(report))
        return
    command_guide(argparse.Namespace(page=page, catalog_id=catalog_id, block=args.block))


def command_guide(args):
    if args.page == "handbook":
        if not args.catalog_id: raise SystemExit('Provide a catalogue id for the Handbook brief')
        try:
            path, data = handbook_support.load(args.catalog_id)
            errors = handbook_support.validate(data)
            contract = handbook_support.schema()
        except (ValueError, json.JSONDecodeError) as exc: raise SystemExit(str(exc))
        print(f"HANDBOOK · contract v{contract['version']}: {contract['purpose']}")
        print(f'Content: {path.relative_to(ROOT)}')
        print('Contract: _data/handbook_schema.json')
        for principle in contract['principles']: print('  · ' + principle)
        layout = data.get('layout', '(missing)')
        print(f"Audience: {data.get('audience', '(missing)')}")
        print(f"Layout: {layout} · {contract['layouts'].get(layout, 'unknown layout')}")
        print('Starting paths: ' + ', '.join(f"{route.get('title', '?')} → #{route.get('id', '?')}" for route in data.get('routes', [])))
        print('Available blocks:')
        for name, purpose in contract['blocks'].items(): print(f'  {name}: {purpose}')
        print('Automated checks:')
        for check in contract['checks']: print('  · ' + check)
        print(f"Source revision: {data.get('source_revision', '(missing)')}")
        for section in data.get('sections', []):
            print(f"  {section.get('id', '?')} · {section.get('standing', '?')} · {section.get('audience', '?')}: {section.get('task', '?')}")
            print('    Sources: ' + ', '.join(ref.get('path', '?') for ref in section.get('sources', [])))
        print('Check: scripts/babb-home handbook check ' + args.catalog_id)
        print('Compare source: scripts/babb-home handbook sources ' + args.catalog_id)
        print('Check external links: scripts/babb-home handbook links ' + args.catalog_id)
        if errors: raise SystemExit('\n'.join(errors))
        return
    if args.page == "design":
        command_design_guide(args.catalog_id)
        return
    schema = load_schema()
    wanted = args.block
    if wanted:
        block = next((b for b in schema["blocks"] if b["id"] == wanted), None)
        if not block:
            raise SystemExit(f"Unknown block '{wanted}'. Blocks: {', '.join(b['id'] for b in schema['blocks'])}")
        print(f"BLOCK · {block['id']} · {block['display_name']} (order {block['order']}, {'required' if block['required'] else 'optional'})")
        print(f"\n  {block['purpose']}" if block.get("purpose") else "")
        if block.get("claims"):
            ch = schema["claim_hierarchy"]
            print("\n  Claims required:")
            print(f"    big   — {ch['big']}")
            print(f"    major — {ch['major']}")
            print(f"    minor — {ch['minor']}")
        if block.get("contract"):
            print("\n  Contract:")
            for item in block["contract"]:
                print(f"    {item}")
        if block.get("footer_links"):
            print("\n  Footer links required:")
            for k, v in block["footer_links"].items():
                print(f"    {k:11} {v}")
        if block.get("links_to"):
            print(f"\n  Links to: {block['links_to']}")
        return

    print("BABB-HOME · Start-page content pattern")
    print(f"Schema version {schema['version']} · source: _data/start_schema.json\n")
    print("Blocks, in order:")
    for b in schema["blocks"]:
        tag = "required" if b["required"] else "optional"
        claims = " · carries claims" if b.get("claims") else ""
        print(f"  {b['order']}. {b['id']:16} ({tag}{claims})  {b['display_name']}")
        if b.get("purpose"):
            print(f"       {b['purpose']}")
    print("\nClaim hierarchy (every claims-bearing block):")
    for level in ("big", "major", "minor"):
        print(f"  {level:6} — {schema['claim_hierarchy'][level]}")
    print("\nAnti-patterns (do not do these on a Start page):")
    for item in schema["anti_patterns"]:
        print(f"  · {item}")
    print(f"\nSourcing rule:\n  {schema['sourcing_rule']}")
    print(f"\nLink rule:\n  {schema['link_rule']}")
    print("\nReading-section post types, lowest weight reads first:")
    for pt in sorted(schema["post_types"], key=lambda p: p["weight"]):
        hints = ", ".join(pt["repo_hints"])
        print(f"  {pt['id']:16} w{pt['weight']}  {pt['description']}")
        print(f"       repo hints: {hints}")
    print("\nAuthoring surface:\n  HTML at the catalogue entry's path. Create it with: scripts/babb-home start scaffold <id>")
    print("  Mark each block with `<!-- BLOCK: <id> -->` and give its wrapper `id=\"block-<id>\"`.")
    print("  Wrapper .section-start. Shared classes: .ptitle .specimen .anatomy .spec .typed-cards")
    print("  .proof-grid .pcard .aside .back .bn-chip .bn-button. Reuse them")
    print("  before inventing a new one. New CSS belongs at the bottom of")
    print("  assets/css/babb-redesign.css inside a fenced /* ... */ block.")
    print(f"\n  For a single block's contract: scripts/babb-home brief --block <id>")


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
    parser.add_argument("--quiet", "-q", action="store_true", help="suppress the agent-guidance banner")
    commands = parser.add_subparsers(dest="command", required=True)
    brief = commands.add_parser("brief", help="Files, rules and current state to read before working on a section")
    brief.add_argument("catalog_id", nargs="?"); brief.add_argument("page", nargs="?", choices=["start", "design", "handbook"])
    brief.add_argument("--block", help="one Start-page block's contract, by id")
    brief.add_argument("--since", help="spec-update coverage since this revision (design page)")
    guide = commands.add_parser("guide", help="Older form of brief: page rules without the section's state")
    guide.add_argument("page", nargs="?", choices=["start", "design"], default="start")
    guide.add_argument("catalog_id", nargs="?", help="with `design`: also print that standard's index")
    design = commands.add_parser("design", help="Create Design page files from a standard's index")
    design_commands = design.add_subparsers(dest="design_command", required=True)
    design_scaffold = design_commands.add_parser("scaffold"); design_scaffold.add_argument("catalog_id")
    handbook = commands.add_parser("handbook", help="Check or edit structured Handbook content")
    handbook_commands = handbook.add_subparsers(dest="handbook_command", required=True)
    for action in ("check", "sources", "links", "open"):
        handbook_commands.add_parser(action).add_argument("catalog_id")
    guide.add_argument("--block", help="Show detail for one block only, by id (e.g. hero, differentiation, overview, framing, builtness, reading)")
    start = commands.add_parser("start", help="Create a Start page from the block schema")
    start_commands = start.add_subparsers(dest="start_command", required=True)
    start_scaffold = start_commands.add_parser("scaffold"); start_scaffold.add_argument("catalog_id"); start_scaffold.add_argument("--replace", action="store_true", help="overwrite an existing Start page")
    section = commands.add_parser("section", help="List or edit a product/standard section")
    section_commands = section.add_subparsers(dest="section_command", required=True)
    section_list = section_commands.add_parser("list"); section_list.add_argument("catalog_id", nargs="?")
    section_open = section_commands.add_parser("open"); section_open.add_argument("catalog_id"); section_open.add_argument("section", choices=SECTION_NAMES)
    status = commands.add_parser("status", help="Show or update section status and its navigation dots")
    status_commands = status.add_subparsers(dest="status_action", required=True)
    status_show = status_commands.add_parser("show"); status_show.add_argument("catalog_id")
    status_set = status_commands.add_parser("set"); status_set.add_argument("catalog_id"); status_set.add_argument("--value", required=True, help="Status text; the first phrase appears above section titles")
    elsewhere = commands.add_parser("elsewhere", help="Configure shared and section-specific links")
    elsewhere_commands = elsewhere.add_subparsers(dest="elsewhere_command", required=True)
    set_links = elsewhere_commands.add_parser("set"); set_links.add_argument("catalog_id"); set_links.add_argument("--repo"); set_links.add_argument("--website"); set_links.add_argument("--x"); set_links.add_argument("--instagram")
    add_link = elsewhere_commands.add_parser("add"); add_link.add_argument("catalog_id"); add_link.add_argument("section", choices=ELSEWHERE_SCOPES); add_link.add_argument("--label", default="Link"); add_link.add_argument("--url", required=True); add_link.add_argument("--kind", default="link", choices=["demo", "interactive", "video", "media", "link"]); add_link.add_argument("--key")
    remove_link = elsewhere_commands.add_parser("remove"); remove_link.add_argument("catalog_id"); remove_link.add_argument("section", choices=ELSEWHERE_SCOPES); remove_link.add_argument("key")
    show_links = elsewhere_commands.add_parser("show"); show_links.add_argument("catalog_id")
    specupd = commands.add_parser("spec-update", help="Semantic currency gate: coverage matrix, stale terms, dispositions")
    specupd.add_argument("catalog_id"); specupd.add_argument("--from", dest="from_rev", required=True)
    specupd.add_argument("--to", dest="to_rev", required=True); specupd.add_argument("--upstream")
    specupd.add_argument("--changed-file", action="append", default=[])
    specupd.add_argument("--waiver", action="append", default=[], help="id=reason owner waiver row")
    specupd.add_argument("--out"); specupd.add_argument("--json", action="store_true")
    sync = commands.add_parser("sync", add_help=False, help="Pull content from the repository that owns it (see _data/sources.json)")
    sync.add_argument("sync_args", nargs=argparse.REMAINDER)
    review = commands.add_parser("review", add_help=False, help="Read Lab artifacts before they are published")
    review.add_argument("review_args", nargs=argparse.REMAINDER)
    note = commands.add_parser("note", add_help=False, help="List on-site pages as notes, including company notes")
    note.add_argument("note_args", nargs=argparse.REMAINDER)
    args, extra = parser.parse_known_args()
    if args.command == "sync":
        raise SystemExit(sources.main(args.sync_args + extra, root=ROOT))
    if args.command == "review":
        import lab_review  # needs BeautifulSoup, which the other commands do not
        raise SystemExit(lab_review.main(args.review_args + extra, root=ROOT))
    if args.command == "note":
        import native_notes
        raise SystemExit(native_notes.main(args.note_args + extra, root=ROOT))
    if extra:
        parser.error(f"unrecognized arguments: {' '.join(extra)}")
    if not args.quiet and args.command not in ("brief", "guide"):
        print(BANNER, file=sys.stderr)
    if args.command == "spec-update":
        waivers = dict(w.split("=", 1) for w in args.waiver)
        changed = list(args.changed_file)
        if args.upstream:
            changed += spec_update.changed_paths(args.upstream, args.from_rev, args.to_rev)
        report = spec_update.build_report(ROOT, args.catalog_id, args.from_rev, args.to_rev, changed, waivers, upstream=args.upstream)
        rendered = spec_update.render_markdown(report)
        if args.out:
            Path(args.out).write_text(rendered, encoding="utf-8")
        print(json.dumps(report, indent=1) if args.json else rendered)
        raise SystemExit(1 if report["errors"] else 0)
    if args.command == "guide":
        command_guide(args)
        return
    entries = catalog_entries()
    if args.command == "brief":
        command_brief(args, entries)
        return
    if args.command == "handbook":
        try:
            if args.handbook_command == 'open':
                if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', args.catalog_id): raise ValueError('Invalid catalogue id')
                path = ROOT / '_data' / 'handbook' / (args.catalog_id + '.json')
                if not path.is_file(): raise ValueError('No Handbook content: ' + str(path))
                editor = shlex.split(os.environ.get('EDITOR', 'vi'))
                raise SystemExit(subprocess.call([*editor, str(path)]))
            path, data = handbook_support.load(args.catalog_id)
            errors = handbook_support.validate(data)
            if errors: raise ValueError('\n'.join(errors))
            if args.handbook_command == 'links':
                results = [(url, *handbook_support.link_status(url)) for url in handbook_support.external_links(data)]
                for url, state, detail in results: print(f'{state}: {url} ({detail})')
                if any(state == 'broken' for _, state, _ in results): raise SystemExit('Some external links are broken')
                if any(state == 'unverified' for _, state, _ in results): raise SystemExit('Some external links could not be verified')
            elif args.handbook_command == 'sources':
                source = sources.load(ROOT).get(args.catalog_id)
                if not source: raise ValueError('No source repository configured for this Handbook')
                checkout = sources.checkout_path(source)
                changes = handbook_support.source_changes(data, checkout)
                print('Source comparison uses local HEAD; fetch the source repository first.')
                if changes: print(changes); raise SystemExit('Handbook sources changed; review before updating the recorded revision')
                print('No changes in declared Handbook sources since ' + data['source_revision'])
            else: print(f"Handbook valid: {path.relative_to(ROOT)} · {len(data['sections'])} sections")
        except (ValueError, json.JSONDecodeError) as exc: raise SystemExit(str(exc))
        return
    if args.command == "design":
        command_design_scaffold(args.catalog_id, entries)
    elif args.command == "start":
        command_start_scaffold(args, entries)
    elif args.command == "section":
        (command_sections if args.section_command == "list" else command_section_open)(args, entries)
    elif args.command == "status":
        command_status(args, entries)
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
