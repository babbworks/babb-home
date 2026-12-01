"""The small deterministic Markdown converter the Lab pages use (stdlib only)."""
import html
import re


class LabPageError(Exception):
    """Input error: fail loudly, do not emit a partial page."""


LIST_ITEM = re.compile(r"^(\s*)(?:[-*]|(\d+)[.)])\s+(.*)$")
HEADING = re.compile(r"^(#{1,4})\s+(.*)$")
LINK_SCHEMES = ("http", "https", "mailto")


def _link(match) -> str:
    """An anchor, or just the label when the address could run script.

    Browsers ignore spaces and control characters inside a scheme, so they are
    removed before it is read. An address with no scheme is a relative one.
    """
    label, href = match.group(1), match.group(2)
    scheme = re.match(r"([^/?#]*?):", re.sub(r"[\x00-\x20]", "", html.unescape(href)))
    if scheme and scheme.group(1).lower() not in LINK_SCHEMES:
        return label
    return f'<a href="{href}">{label}</a>'


def _inline(text: str) -> str:
    """Inline markdown: code, bold, italic, links. Input is escaped.

    Code spans are set aside before bold/italic run, so a ``*`` inside
    `code` can never open an emphasis tag, while bold may still contain code.
    """
    codes = []

    def stash(match):
        codes.append("<code>" + html.escape(match.group(1)) + "</code>")
        return f"\x00{len(codes) - 1}\x00"

    seg = html.escape(re.sub(r"`([^`]+)`", stash, text.replace("\x00", "")))
    seg = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", seg)
    seg = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", seg)
    seg = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _link, seg)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], seg)


def _is_table_sep(line: str) -> bool:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def _is_table_start(lines: list, i: int) -> bool:
    return "|" in lines[i] and i + 1 < len(lines) and _is_table_sep(lines[i + 1])


def _ends_list_item(lines: list, i: int) -> bool:
    """Whether line `i` begins something other than more of the current item."""
    stripped = lines[i].strip()
    return (not stripped or stripped == "---" or stripped.startswith(">")
            or lines[i].startswith("```") or HEADING.match(lines[i]) is not None
            or _is_table_start(lines, i))


def _list(lines: list, i: int):
    """(html, next line) for the list starting at line `i`.

    A line with no marker continues the item above it: Lab notes are
    hard-wrapped, so most items span several lines.
    """
    first = LIST_ITEM.match(lines[i])
    number = first.group(2)
    items = [[first.group(3)]]
    i += 1
    while i < len(lines):
        item = LIST_ITEM.match(lines[i])
        if item:
            if (item.group(2) is None) != (number is None) and not item.group(1):
                break
            items.append([item.group(3)])
        elif _ends_list_item(lines, i):
            break
        else:
            items[-1].append(lines[i].strip())
        i += 1
    tag = "ul" if number is None else "ol"
    start = f' start="{number}"' if number not in (None, "1") else ""
    body = "".join(f"<li>{_inline(' '.join(item))}</li>" for item in items)
    return f"<{tag}{start}>{body}</{tag}>", i


def _table(lines: list, i: int):
    def cells(line):
        return [c.strip() for c in line.strip().strip("|").split("|")]

    out = ["<table><thead><tr>" + "".join(
        f"<th>{_inline(c)}</th>" for c in cells(lines[i])) + "</tr></thead><tbody>"]
    i += 2
    while i < len(lines) and "|" in lines[i] and lines[i].strip():
        out.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in cells(lines[i])) + "</tr>")
        i += 1
    out.append("</tbody></table>")
    return "\n".join(out), i


def md_to_html(md: str) -> str:
    """Markdown to HTML. A `#` heading becomes <h2>: the page owns <h1>."""
    lines = md.splitlines()
    out, para = [], []
    i = 0

    def flush():
        if para:
            out.append("<p>" + _inline(" ".join(para)) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        heading = HEADING.match(line)
        if line.startswith("```"):
            flush()
            end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith("```")), None)
            if end is None:
                raise LabPageError("unterminated fenced code block in markdown input")
            out.append("<pre><code>" + html.escape("\n".join(lines[i + 1:end])) + "</code></pre>")
            i = end + 1
        elif not stripped:
            flush()
            i += 1
        elif heading:
            flush()
            level = len(heading.group(1)) + 1
            out.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
            i += 1
        elif stripped == "---":
            flush()
            out.append("<hr>")
            i += 1
        elif stripped.startswith(">"):
            flush()
            quoted = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quoted.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>" + md_to_html("\n".join(quoted)) + "</blockquote>")
        elif _is_table_start(lines, i):
            flush()
            table, i = _table(lines, i)
            out.append(table)
        elif LIST_ITEM.match(line):
            flush()
            block, i = _list(lines, i)
            out.append(block)
        else:
            para.append(stripped)
            i += 1
    flush()
    return "\n".join(out)


def first_heading(md: str) -> str:
    """The text of the opening `# ` heading, without markdown marks, or ""."""
    for line in md.splitlines():
        if line.strip():
            match = re.match(r"^#\s+(.*)$", line)
            return re.sub(r"[`*]", "", match.group(1)).strip() if match else ""
    return ""


def drop_title(md: str) -> str:
    """`md` without its opening `# ` heading: the page already shows a title."""
    if not first_heading(md):
        return md
    lines = md.lstrip("\n").splitlines()
    return "\n".join(lines[1:])


def split_h2_sections(md: str) -> list:
    """Split markdown into (heading, body) by `## ` headings.

    Text before the first `## ` heading is returned under heading None.
    """
    sections, title, body = [], None, []
    for line in md.splitlines():
        match = re.match(r"^##\s+(.*)$", line)
        if match:
            sections.append((title, "\n".join(body).strip()))
            title, body = match.group(1).strip(), []
        else:
            body.append(line)
    sections.append((title, "\n".join(body).strip()))
    return [(t, b) for t, b in sections if t is not None or b]
