"""What a Lab folder says about itself: names, footprint, materials, exhibits.

Everything here is read from files the Lab already keeps, so a new Lab gets
its card and its pages without any change to the website.
"""
import datetime
import glob
import html
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from lab_markdown import LIST_ITEM, drop_title, first_heading, split_h2_sections  # noqa: F401

OWNER = "peers8862"
# Strongest first: a section with several relations shows the strongest.
RELATIONS = ("changes", "demonstrates", "tests", "uses")
MATERIAL_GROUPS = ("Reports", "Tables", "Notes", "Preparation notes", "Before the Lab")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "material"


def _sentence(text: str) -> str:
    return text[:1].upper() + text[1:]


def _from_stem(stem: str) -> str:
    return _sentence(stem.replace("-", " ").replace("_", " "))


# ---------------------------------------------------------------- names

def display_title(lab: dict, lab_dir: Path) -> str:
    return first_heading(_read(lab_dir / "README.md")) or _from_stem(str(lab["title"]))


def date_label(created: str) -> str:
    try:
        day = datetime.date.fromisoformat(created)
    except ValueError:
        return created
    return f"{day.day} {day.strftime('%b %Y')}"


def author_label(author: str) -> str:
    """The website shows no personal name for the owner (Labs spec, section 4)."""
    return "" if author == OWNER else _sentence(author)


# ---------------------------------------------------------------- footprint

@dataclass
class Footprint:
    cells: list          # [{"id", "title", "relation"}] in design order
    proposed: bool       # read from the footprint note, not recorded in lab.json

    @property
    def touched(self) -> int:
        return sum(1 for c in self.cells if c["relation"])

    @property
    def label(self) -> str:
        if not self.touched:
            return "No design sections recorded"
        verb = "Proposed to touch" if self.proposed else "Touches"
        return f"{verb} {self.touched} of {len(self.cells)} design sections"

    @property
    def description(self) -> str:
        """The strip in words, for screen readers and tooltips."""
        parts = []
        for relation in RELATIONS:
            titles = [c["title"] for c in self.cells if c["relation"] == relation]
            if titles:
                parts.append(f"{relation} {', '.join(titles)}")
        text = _sentence("; ".join(parts)) if parts else "No design sections recorded"
        return f"Proposed: {text}" if parts and self.proposed else text


def load_sections(checkout: Path) -> list:
    """(id, title) of each design section, in the standard's own order."""
    path = Path(checkout) / "design" / "stream.json"
    try:
        rows = json.loads(_read(path) or "{}").get("sections", [])
    except json.JSONDecodeError:
        return []
    return [(r["id"], r.get("title", r["id"])) for r in rows if r.get("id")]


def _strongest(pairs, known: set) -> dict:
    found = {}
    for section, relation in pairs:
        if section in known and relation in RELATIONS:
            if section not in found or RELATIONS.index(relation) < RELATIONS.index(found[section]):
                found[section] = relation
    return found


def footprint(lab: dict, lab_dir: Path, sections: list, elements: dict) -> Footprint:
    known = {section for section, _ in sections}
    recorded = []
    for engage in lab.get("engages") or []:
        kind, _, name = str(engage.get("ref", "")).partition(":")
        if kind in ("section", "element"):
            recorded.append((elements.get(name, name) if kind == "element" else name,
                             engage.get("how", "")))
    found, proposed = _strongest(recorded, known), False
    if not found:
        note = _read(lab_dir / "notes" / "standard-footprint.md")
        rows = re.findall(r"^\s*[-*]\s+\*\*([a-z]+)\*\*\s+`([a-z0-9-]+)`", note, re.MULTILINE)
        found = _strongest(((section, relation) for relation, section in rows), known)
        proposed = bool(found)
    return Footprint([{"id": i, "title": t, "relation": found.get(i, "")} for i, t in sections],
                     proposed)


# ---------------------------------------------------------------- materials

@dataclass
class Material:
    source: Path
    slug: str
    title: str
    group: str
    repo_path: str


def materials(lab_dir: Path) -> list:
    """Every file in the Lab that gets its own readable page.

    Notes .md (except the landing and footprint notes, which have their own
    tabs, and the decisions note, which the record shows) plus evidence .md
    reports and .csv tables. Code, logs and xlsx stay linked from the record.
    """
    found = []

    def add(source: Path, prefix: str, group: str):
        title = (first_heading(_read(source)) if source.suffix == ".md" else "") \
            or _from_stem(source.stem)
        found.append(Material(source, f"{prefix}-{source.stem}", title, group,
                              f"labs/{lab_dir.name}/{source.relative_to(lab_dir).as_posix()}"))

    for note in sorted((lab_dir / "notes").glob("*.md")):
        if note.name in ("landing.md", "standard-footprint.md") or "decisions-from-chat" in note.name:
            continue
        add(note, "notes", "Preparation notes" if "-prep-" in note.name else "Notes")
    evidence = lab_dir / "evidence"
    for report in sorted(evidence.rglob("*.md")):
        if report.name != "README.md":
            add(report, "evidence", "Reports")
    for table in sorted(evidence.rglob("*.csv")):
        add(table, "evidence", "Tables")
    for table in sorted((lab_dir / "data").glob("*.csv")):
        add(table, "data", "Tables")
    return found


# ---------------------------------------------------------------- exhibits

@dataclass
class ExhibitFile:
    source: Path
    kind: str                    # "page" (embedded) or "material" (shown in place)
    title: str
    material: Material = None


@dataclass
class Exhibit:
    id: str
    label: str
    summary: str                 # markdown
    files: list = field(default_factory=list)
    links: list = field(default_factory=list)    # files shown as links only


def page_title(source: Path) -> str:
    """An artifact page's own name: its <h1>, else its <title>, else the file."""
    text = _read(source)
    for tag in ("h1", "title"):
        match = re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", text, re.DOTALL | re.IGNORECASE)
        if match:
            name = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", match.group(1))).split())
            if name:
                return name
    return _from_stem(source.stem)


def _inside(path: Path, lab_dir: Path) -> bool:
    """A real file of this Lab: no `..` and no symbolic link on the way."""
    return path.is_file() and path.resolve() == path and lab_dir in path.parents


def resolve_mention(token: str, lab_dir: Path, previous: Path = None) -> list:
    """The Lab files a code span in the landing note refers to.

    Accepts a path, a bare file name, a `*` pattern, or `...-suffix.html`
    meaning "the file just named, with this ending".
    """
    try:
        if token.startswith("..."):
            found = [previous.parent / (previous.stem + token[3:])] if previous else []
        elif token.startswith("/") or ".." in token:
            found = []
        elif "*" in token:
            found = sorted(lab_dir.glob(token))
        elif "/" in token or (lab_dir / token).is_file():
            found = [lab_dir / token]
        else:
            named = sorted(lab_dir.rglob(glob.escape(token)))
            beside = [p for p in named if previous and p.parent == previous.parent]
            found = (beside or named)[:1]
        return [p for p in found if _inside(p, lab_dir)]
    except (OSError, ValueError):
        return []


def _bullets_and_remarks(body: str):
    bullets, remarks, current = [], [], None
    for line in body.splitlines():
        item = LIST_ITEM.match(line)
        if item:
            bullets.append([item.group(3)])
            current = bullets[-1]
        elif not line.strip():
            current = None
            remarks.append("")
        elif current is not None:
            current.append(line.strip())
        else:
            remarks.append(line)
    return [" ".join(b) for b in bullets], "\n".join(remarks).strip()


def _exhibit_file(source: Path, lab_dir: Path, by_source: dict):
    if source.suffix == ".html" and source.parent == lab_dir / "artifacts":
        return ExhibitFile(source, "page", page_title(source))
    if source in by_source:
        return ExhibitFile(source, "material", by_source[source].title, by_source[source])
    return None


def _listed_exhibits(bullets: list, lab_dir: Path, by_source: dict) -> list:
    """One exhibit per bold name in the list, holding the files named after it."""
    exhibits, previous = [], None
    for bullet in bullets:
        names = list(re.finditer(r"\*\*(.+?)\*\*", bullet))
        summary = bullet.split(" — ", 1)[1] if " — " in bullet else ""
        for index, name in enumerate(names):
            end = names[index + 1].start() if index + 1 < len(names) else len(bullet)
            exhibit = Exhibit("", re.sub(r"[`*]", "", name.group(1)).strip(), _sentence(summary))
            for token in re.findall(r"`([^`]+)`", bullet[name.end():end]):
                for source in resolve_mention(token, lab_dir, previous):
                    previous = source
                    shown = _exhibit_file(source, lab_dir, by_source)
                    if shown:
                        exhibit.files.append(shown)
                    else:
                        exhibit.links.append(source)
            if exhibit.files:
                exhibits.append(exhibit)
    return exhibits


def exhibits(lab_dir: Path, found: list):
    """(exhibits, closing remarks) for a Lab.

    The landing note's "Exhibits" list decides the tabs and their order, and
    pages it leaves out share a last tab. Without such a list every artifact
    page gets a tab; a Lab with no pages shows its reports.
    """
    by_source = {m.source: m for m in found}
    sections = dict(split_h2_sections(_read(lab_dir / "notes" / "landing.md")))
    body = next((text for title, text in sections.items()
                 if title and title.lower().startswith("exhibits")), "")
    bullets, remarks = _bullets_and_remarks(body)
    result = _listed_exhibits(bullets, lab_dir, by_source)
    pages = [ExhibitFile(p, "page", page_title(p))
             for p in sorted((lab_dir / "artifacts").glob("*.html")) if _inside(p, lab_dir)]
    if result:
        shown = {f.source for e in result for f in e.files}
        spare = [p for p in pages if p.source not in shown]
        if spare:
            result.append(Exhibit("", "More pages",
                                  "Pages in this Lab that its guide does not list.", spare))
    else:
        loose = pages or [ExhibitFile(m.source, "material", m.title, m)
                          for m in found if m.group == "Reports"]
        result = [Exhibit("", f.title, "", [f]) for f in loose]
        remarks = ""
    taken = set()
    for exhibit in result:
        base = candidate = slugify(exhibit.label)
        number = 2
        while candidate in taken:
            candidate, number = f"{base}-{number}", number + 1
        exhibit.id = candidate
        taken.add(candidate)
    return result, remarks
