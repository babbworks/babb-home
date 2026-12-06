"""HTML for a Lab's mini-site: masthead, tabs and the page behind each tab.

Pages sit inside the site layout `catalog-section`; styles are in
assets/css/stream-labs.css and tab behaviour in assets/js/stream-labs.js.
"""
import csv
import html
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from lab_markdown import LabPageError, drop_title, md_to_html, split_h2_sections
from lab_model import MATERIAL_GROUPS, Footprint

LABS_URL = "/labs/"
TABS = (("overview", "Overview", ""), ("exhibits", "Exhibits", "exhibits/"),
        ("standard", "In the standard", "standard/"), ("materials", "Materials", "materials/"),
        ("record", "Record", "record/"))


def esc(value) -> str:
    return html.escape(str(value))


@dataclass
class LabSite:
    """Everything the pages of one Lab are drawn from."""
    lab: dict
    lab_dir: Path
    status: dict
    title: str
    date: str
    author: str
    footprint: Footprint
    materials: list
    exhibits: list
    remarks: str = ""
    related_links: list = field(default_factory=list)   # (title, url)
    elements: dict = field(default_factory=dict)
    design_url: str = "/standards/stream/design/"
    repo_url: str = "https://github.com/babbworks/stream"
    source_branch: str = "main"
    repo_root: Path = None
    lab_root: str = "labs"
    collection_id: str = "stream"
    collection_name: str = "STREAM"
    collection_kind: str = "standard"
    legacy_root: str = ""

    @property
    def lab_id(self) -> str:
        return self.lab["id"]

    @property
    def base(self) -> str:
        return self.lab["base"]["commit"]

    @property
    def global_url(self) -> str:
        return f"{LABS_URL}{self.collection_id}/{self.lab_id}/"

    def note(self, name: str) -> str:
        path = self.lab_dir / "notes" / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    def has(self, tab: str) -> bool:
        if tab == "exhibits":
            return bool(self.exhibits)
        if tab == "materials":
            return bool(self.materials or self.related_links)
        if tab == "standard":
            if self.collection_kind != "standard":
                return False
            return bool(self.footprint.touched or self.note("standard-footprint.md")
                        or self.lab.get("engages"))
        return True

    def source_url(self, source: Path) -> str:
        inside = source.relative_to(self.lab_dir).as_posix()
        return f"{self.repo_url}/blob/{self.source_branch}/{self.lab_root}/{self.lab_id}/{inside}"

    def file_url(self, target: Path) -> str:
        """Where a file the Lab text links to can be read, or "" if nowhere."""
        repo_root = self.repo_root
        if not (target.exists() and repo_root and repo_root in target.parents):
            return ""
        for material in self.materials:
            if material.source == target:
                return f"{self.global_url}materials/{material.slug}/"
        kind = "tree" if target.is_dir() else "blob"
        return f"{self.repo_url}/{kind}/{self.source_branch}/{target.relative_to(repo_root).as_posix()}"

    def _repoint(self, page_html: str, folder: Path) -> str:
        """Rewrite links written relative to a source file in `folder`."""
        def link(match):
            href, label = match.group(1), match.group(2)
            if re.match(r"[a-z][a-z0-9+.-]*:|#|/", href, re.IGNORECASE):
                return match.group(0)
            path, mark, fragment = html.unescape(href).partition("#")
            url = self.file_url((folder / path).resolve())
            return f'<a href="{esc(url + mark + fragment)}">{label}</a>' if url else label

        return re.sub(r'<a href="([^"]*)">(.*?)</a>', link, page_html)

    def markdown(self, text: str, folder: Path = None) -> str:
        """Markdown from a file in `folder` (default: the Lab's notes), with its
        links repointed and element and section ids linked to the Design page."""
        sections = {c["id"] for c in self.footprint.cells} | set(self.elements.values())

        def link(match):
            token = match.group(2)
            if token in self.elements or token in sections:
                return f'<a href="{esc(self.design_url)}#{token}"><code>{token}</code></a>'
            return match.group(0)

        rendered = self._repoint(md_to_html(text), folder or self.lab_dir / "notes")
        # A code span that is already a link's label stays as it is.
        return scroll_tables(re.sub(r"(<a [^>]*>.*?</a>)|<code>([^<]+)</code>",
                                    lambda m: m.group(1) or link(m), rendered))


def scroll_tables(page: str) -> str:
    """Let every table scroll in place instead of widening the page."""
    return page.replace("<table>", '<div class="tscroll"><table>').replace("</table>", "</table></div>")


def footprint_strip(footprint: Footprint) -> str:
    cells = "".join(
        f'<span class="lab-cell{" is-" + c["relation"] if c["relation"] else ""}" '
        f'title="{esc(c["title"])}{": " + c["relation"] if c["relation"] else ""}"></span>'
        for c in footprint.cells)
    proposed = " is-proposed" if footprint.proposed else ""
    return (f'<div class="lab-footprint{proposed}" role="img" '
            f'aria-label="{esc(footprint.description)}">{cells}</div>')


def _tabs(site: LabSite, current: str, up: str) -> str:
    counts = {"exhibits": len(site.exhibits),
              "materials": len(site.materials) + len(site.related_links)}
    links = []
    for key, label, path in TABS:
        if not site.has(key):
            continue
        marked = ' aria-current="page"' if key == current else ""
        count = f' <span class="lab-count">{counts[key]}</span>' if key in counts else ""
        links.append(f'<a href="{up + path or "./"}"{marked}>{label}{count}</a>')
    return f'<nav class="lab-tabs" aria-label="Lab sections">{"".join(links)}</nav>'


def _masthead(site: LabSite, current: str, up: str, heading: bool) -> str:
    full = current == "overview"
    status = site.status["status"]
    badge = f'<span class="lab-status is-{esc(status.lower())}">{esc(status.capitalize())}</span>'
    name = (f"<h1>{esc(site.title)}</h1>" if heading
            else f'<p class="lab-name"><a href="{up or "./"}">{esc(site.title)}</a></p>')
    parts = [f'<p class="lab-crumb"><a href="{LABS_URL}">All labs</a></p>',
             f'<div class="lab-heading">{name}{badge}</div>']
    if full:
        facts = [("Opened", esc(site.date))]
        if site.author:
            facts.append(("By", esc(site.author)))
        facts.append(("Built on", f'<a href="{site.repo_url}/commit/{site.base}">'
                                  f"<code>{site.base[:7]}</code></a>"))
        listed = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts)
        parts.append(f'<p class="lab-question">{esc(site.lab["question"])}</p>')
        mapping = (f'<div class="lab-mapping">{footprint_strip(site.footprint)}'
                   f"<p>{esc(site.footprint.label)}</p></div>") if site.footprint.cells else ""
        parts.append(f'<div class="lab-facts"><dl>{listed}</dl>{mapping}</div>')
    compact = "" if full else " is-compact"
    return (f'<header class="lab-masthead{compact}"><div class="lab-shell">{"".join(parts)}'
            f"{_tabs(site, current, up)}</div></header>")


def page(site: LabSite, current: str, body: str, depth: int = 1, heading: bool = True,
         title: str = "") -> str:
    """A complete Jekyll page. `depth` counts folders below the Lab's own."""
    labels = {key: label for key, label, _ in TABS}
    name = title or (f"{site.title} ({site.collection_name} lab)" if current == "overview"
                     else f"{labels[current]}: {site.title}")
    front = ("---\nlayout: catalog-section\n"
             f"title: {json.dumps(name, ensure_ascii=False)}\n"
             f"catalog_id: {site.collection_id}\ncatalog_section: labs\n"
             # Lab text is shown as written: `{{ }}` in a note is not a template tag.
             "render_with_liquid: false\n---\n"
             '<link rel="stylesheet" href="/assets/css/stream-labs.css">\n'
             '<script src="/assets/js/stream-labs.js" defer></script>\n')
    return (front + f'<div class="lab-site lab-page-{current}">\n'
            + _masthead(site, current, "../" * depth, heading)
            + f'\n<div class="lab-shell lab-body">\n{body}\n</div>\n</div>\n')


def _section(title: str, body: str, extra: str = "") -> str:
    return f'<section{extra}><h2>{esc(title)}</h2>{body}</section>'


# ---------------------------------------------------------------- overview

def _touched_list(site: LabSite, every: bool = False) -> str:
    rows = []
    for cell in site.footprint.cells:
        if not (cell["relation"] or every):
            continue
        relation = cell["relation"] or "untouched"
        rows.append(f'<li class="is-{relation}"><span class="lab-relation">'
                    f'{relation.capitalize() if cell["relation"] else "Not touched"}</span>'
                    f'<a href="{site.design_url}#{esc(cell["id"])}">{esc(cell["title"])}</a></li>')
    proposed = " is-proposed" if site.footprint.proposed else ""
    return f'<ul class="lab-sections{proposed}">{"".join(rows)}</ul>' if rows else ""


def _orientation(site: LabSite) -> str:
    """The Lab's own guide; without one, its README."""
    guide = dict(split_h2_sections(site.note("landing.md")))
    wanted = ("Start here", "What we found", "A path through the Lab")
    if not guide:
        readme = site.lab_dir / "README.md"
        guide = dict(split_h2_sections(readme.read_text(encoding="utf-8"))) if readme.is_file() else {}
        wanted = ("What was done", "What was learned")
    folder = site.lab_dir / "notes" if wanted[0] == "Start here" else site.lab_dir
    parts = [_section(title, site.markdown(guide[title], folder))
             for title in wanted if title in guide]
    if "What we found" not in guide and site.status["learned"] and "What was learned" not in guide:
        parts.append(_section("What we found", f"<p>{esc(site.status['learned'])}</p>"))
    return "".join(parts) or "<p>This Lab has no written account yet.</p>"


def overview(site: LabSite) -> str:
    main = [_orientation(site)]
    if site.exhibits:
        items = "".join(
            f'<li><a href="exhibits/#{e.id}">{esc(e.label)}</a>'
            + (site.markdown(e.summary) if e.summary else "") + "</li>"
            for e in site.exhibits)
        main.append(_section("Exhibits", f'<ul class="lab-exhibit-index">{items}</ul>'))
    aside = []
    if site.status["learned"]:
        aside.append(_section(
            "Status note", f"<p>{esc(site.status['learned'])}</p>"
            f'<p class="lab-meta">Recorded {esc(site.status["date"])}.</p>'))
    if site.footprint.touched:
        warning = ('<p class="lab-meta">A proposed mapping; the Lab has not recorded it.</p>'
                   if site.footprint.proposed else "")
        aside.append(_section("In the standard", warning + _touched_list(site)))
    aside.append(_section(
        "Source", f'<ul><li><a href="{site.repo_url}/tree/main/labs/{esc(site.lab_id)}/">'
        "Lab folder on GitHub</a></li>"
        f'<li><a href="{site.repo_url}/commit/{site.base}">Base commit</a></li></ul>'
        f'<p class="lab-meta">Lab id <code>{esc(site.lab_id)}</code></p>'))
    body = (f'<div class="lab-columns"><div class="lab-prose">{"".join(main)}</div>'
            f'<aside class="lab-aside">{"".join(aside)}</aside></div>')
    return page(site, "overview", body, depth=0)


# ---------------------------------------------------------------- exhibits

def _table_from_csv(source: Path) -> str:
    try:
        rows = list(csv.reader(source.read_text(encoding="utf-8").splitlines()))
    except (csv.Error, UnicodeDecodeError) as error:
        raise LabPageError(f"cannot read CSV {source}: {error}")
    if not rows:
        return "<p><em>Empty table.</em></p>"
    head = "".join(f"<th>{esc(c)}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in rows[1:])
    return (f'<p class="lab-meta">{len(rows) - 1} rows.</p>'
            + scroll_tables(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"))


def material_content(site: LabSite, source: Path) -> str:
    if source.suffix == ".csv":
        return _table_from_csv(source)
    return site.markdown(drop_title(source.read_text(encoding="utf-8")), source.parent)


def _view(site: LabSite, view_id: str, shown) -> str:
    if shown.kind == "page":
        href = f"../artifacts/{esc(shown.source.name)}"
        link = f'<a href="{href}">Open full page</a>'
        content = (f'<iframe data-src="{href}" title="{esc(shown.title)}" '
                   # Reviewed pages may also save files and ask before clearing what was typed.
                   'sandbox="allow-scripts allow-same-origin allow-downloads allow-modals"></iframe>')
    else:
        link = f'<a href="../materials/{esc(shown.material.slug)}/">Open as a page</a>'
        content = f'<div class="lab-prose lab-report">{material_content(site, shown.source)}</div>'
    return (f'<div class="lab-view" id="view-{view_id}" data-view="{view_id}">'
            f'<p class="lab-view-bar"><code>{esc(shown.source.name)}</code>{link}</p>{content}</div>')


def exhibits_page(site: LabSite) -> str:
    tabs, panels = [], []
    for number, exhibit in enumerate(site.exhibits):
        chosen = "true" if number == 0 else "false"
        tabs.append(f'<button type="button" role="tab" id="tab-{exhibit.id}" '
                    f'aria-controls="panel-{exhibit.id}" aria-selected="{chosen}" '
                    f'data-tab="{exhibit.id}">{esc(exhibit.label)}</button>')
        views, switches = [], []
        for index, shown in enumerate(exhibit.files):
            # "--" never occurs in an exhibit id, so the two cannot collide.
            view_id = f"{exhibit.id}--{index + 1}"
            switches.append(f'<button type="button" role="tab" aria-controls="view-{view_id}" '
                            f'aria-selected="{"true" if index == 0 else "false"}" '
                            f'data-tab="{view_id}">{esc(shown.title)}</button>')
            views.append(_view(site, view_id, shown))
        switcher = (f'<div class="lab-files" role="tablist" aria-label="Files">{"".join(switches)}</div>'
                    if len(switches) > 1 else "")
        also = "".join(f'<li><a href="{esc(site.source_url(p))}"><code>{esc(p.name)}</code></a></li>'
                       for p in exhibit.links)
        also = f'<div class="lab-also"><p>Source on GitHub</p><ul>{also}</ul></div>' if also else ""
        summary = (f'<div class="lab-panel-summary">{site.markdown(exhibit.summary)}</div>'
                   if exhibit.summary else "")
        panels.append(f'<section class="lab-panel" role="tabpanel" id="panel-{exhibit.id}" '
                      f'aria-labelledby="tab-{exhibit.id}"><h2>{esc(exhibit.label)}</h2>'
                      f"{summary}{switcher}{''.join(views)}{also}</section>")
    remarks = (f'<div class="lab-prose lab-remarks">{site.markdown(site.remarks)}</div>'
               if site.remarks else "")
    body = ('<div class="lab-exhibits" data-lab-exhibits>'
            f'<div class="lab-rail" role="tablist" aria-label="Exhibits" aria-orientation="vertical">'
            f'{"".join(tabs)}</div><div class="lab-panels">{"".join(panels)}{remarks}</div></div>')
    return page(site, "exhibits", body)


# ---------------------------------------------------------------- standard

def standard_page(site: LabSite) -> str:
    parts = []
    if site.footprint.cells:
        warning = ('<p class="lab-notice">This is a proposed mapping. The Lab has not '
                   "recorded which sections it engages.</p>" if site.footprint.proposed else "")
        parts.append(_section("Design sections", warning + _touched_list(site, every=True),
                              ' class="lab-aside"'))
    note = site.note("standard-footprint.md")
    if note:
        detail = _section("Element by element", site.markdown(drop_title(note)))
    else:
        rows = "".join(f"<tr><td><code>{esc(e.get('ref', ''))}</code></td>"
                       f"<td>{esc(e.get('how', ''))}</td></tr>"
                       for e in site.lab.get("engages") or [])
        detail = _section("Recorded engagements", scroll_tables(
            "<table><thead><tr><th>Reference</th><th>How</th></tr></thead>"
            f"<tbody>{rows}</tbody></table>")) if rows else ""
    body = (f'<div class="lab-columns is-reversed">{"".join(parts)}'
            f'<div class="lab-prose">{detail}</div></div>')
    return page(site, "standard", body)


# ---------------------------------------------------------------- materials

def _groups(site: LabSite):
    """(group name, [(title, url from materials/, file name, slug)])."""
    grouped = {name: [] for name in MATERIAL_GROUPS}
    for m in site.materials:
        grouped[m.group].append((m.title, f"{m.slug}/", m.source.name, m.slug))
    for title, url in site.related_links:
        grouped["Before the Lab"].append((title, url, "", ""))
    return [(name, items) for name, items in grouped.items() if items]


def materials_page(site: LabSite) -> str:
    sections = []
    for name, items in _groups(site):
        listed = "".join(
            f'<li><a href="{esc(url)}">{esc(title)}</a>'
            + (f"<code>{esc(source)}</code>" if source else "") + "</li>"
            for title, url, source, _ in items)
        hint = ('<p class="lab-meta">From the same exploration, written before it became a Lab.</p>'
                if name == "Before the Lab" else "")
        sections.append(f'<section class="lab-material-group"><h2>{name}</h2>{hint}'
                        f"<ul>{listed}</ul></section>")
    note = ('<p class="lab-meta">Reports, notes and tables as readable pages. Code, logs and '
            'data files are listed in the <a href="../record/">record</a>.</p>')
    return page(site, "materials", note + f'<div class="lab-material-groups">{"".join(sections)}</div>')


def material_page(site: LabSite, number: int) -> str:
    current = site.materials[number]
    side = []
    for name, items in _groups(site):
        listed = "".join(
            f'<li><a href="{esc("../" + url if slug else url)}"'
            f'{" aria-current=" + chr(34) + "page" + chr(34) if slug == current.slug else ""}>'
            f"{esc(title)}</a></li>" for title, url, _, slug in items)
        side.append(f"<p>{name}</p><ul>{listed}</ul>")
    # Previous and next follow the order of the side list.
    order = [slug for _, items in _groups(site) for _, _, _, slug in items if slug]
    titles = {m.slug: m.title for m in site.materials}
    at = order.index(current.slug)
    steps = "".join(
        f'<a class="is-{kind}" href="../{esc(order[i])}/"><span>{label}</span>{esc(titles[order[i]])}</a>'
        for kind, label, i in (("previous", "Previous", at - 1), ("next", "Next", at + 1))
        if 0 <= i < len(order))
    article = (f'<article class="lab-prose lab-material"><h1>{esc(current.title)}</h1>'
               f'<p class="lab-meta"><code>{esc(current.source.name)}</code> '
               f'<a href="{esc(site.repo_url)}/blob/main/{esc(current.repo_path)}">'
               "View the source file</a></p>"
               f"{material_content(site, current.source)}"
               f'<nav class="lab-steps" aria-label="Materials in order">{steps}</nav></article>')
    side_nav = (f'<details class="lab-side" open><summary>All materials</summary>'
                f'<nav aria-label="Materials">{"".join(side)}</nav></details>')
    return page(site, "materials", f'<div class="lab-columns is-reversed">{side_nav}{article}</div>',
                depth=2, heading=False, title=f"{current.title}: {site.title}")


# ---------------------------------------------------------------- record

def record_page(site: LabSite, parts: list) -> str:
    content = "".join(parts)
    headings = re.findall(r'<h2 id="(s-[^"]+)">([^<]+)</h2>', content)
    index = "".join(f'<li><a href="#{anchor}">{title}</a></li>' for anchor, title in headings)
    side = (f'<details class="lab-side" open><summary>On this page</summary>'
            f'<nav aria-label="Record sections"><ul>{index}</ul></nav></details>')
    body = (f'<div class="lab-columns is-reversed">{side}'
            f'<div class="lab-prose lab-record">{scroll_tables(content)}</div></div>')
    return page(site, "record", body)
