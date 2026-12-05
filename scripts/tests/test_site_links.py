#!/usr/bin/env python3
"""Sitewide checks on a built Babb Home site.

    python3 scripts/tests/test_site_links.py _site            # check; exit 1 on failure
    python3 scripts/tests/test_site_links.py _site --report   # list every broken target

Fails when
  * an internal href/src points at nothing in the build (unless the target is
    listed in site_links_known.txt, the reviewed list of legacy breakage),
  * a link attribute still holds unrendered Liquid ("{{" or "{%"),
  * repository tooling or internal notes are published (see _config.yml exclude),
  * a page outside /assets/ has no <title>.
Warns when a known entry no longer breaks, so the list only shrinks.
"""
import argparse
import os
import sys
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
KNOWN = HERE / "site_links_known.txt"
SKIP_PREFIXES = ("#", "mailto:", "tel:", "javascript:", "data:", "blob:", "//")
# Must never be served; kept in the repository only (docs/site-inventory.md).
UNPUBLISHED = ["scripts", "babb-new", "content-creation.md", "- MANAGEMENT", "package.json",
               "package-lock.json", "node_modules", "docs", "imported-pages", "_drafts"]


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.title, self._in_title = [], "", False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True
        for key, value in attrs:
            if key in ("href", "src") and value:
                self.links.append(value.strip())

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def exists(site, path):
    target = site / unquote(path).lstrip("/")
    if path.endswith("/"):
        return (target / "index.html").is_file()
    return target.exists() or target.with_name(target.name + ".html").is_file() or (target / "index.html").is_file()


def load_known():
    if not KNOWN.exists():
        return set()
    lines = (line.split("#", 1)[0].strip() for line in KNOWN.read_text(encoding="utf-8").splitlines())
    return {line for line in lines if line}


def scan(site, baseurl):
    broken, liquid, untitled = defaultdict(set), defaultdict(set), []
    for file in sorted(site.rglob("*.html")):
        rel = "/" + file.relative_to(site).as_posix()
        page = Page()
        page.feed(file.read_text(encoding="utf-8", errors="replace"))
        # Pages need a <title>; fragments under /assets/ are iframe embeds and are exempt.
        if not page.title.strip() and not rel.startswith("/assets/"):
            untitled.append(rel)
        for link in page.links:
            if "{{" in link or "{%" in link:
                liquid[link].add(rel)
                continue
            parts = urlsplit(link)
            if parts.scheme or link.startswith(SKIP_PREFIXES) or not parts.path:
                continue
            path = parts.path
            if path.startswith("/"):
                if baseurl and path.startswith(baseurl):
                    path = path[len(baseurl):] or "/"
            else:
                path = os.path.normpath(os.path.join(os.path.dirname(rel), path)) + ("/" if path.endswith("/") else "")
            if not exists(site, path):
                broken[path].add(rel)
    return broken, liquid, untitled


def main():
    parser = argparse.ArgumentParser(description=(__doc__ or "").strip().splitlines()[0])
    parser.add_argument("site", type=Path)
    parser.add_argument("--baseurl", default="", help="baseurl the site was built with, e.g. /babb-home")
    parser.add_argument("--report", action="store_true", help="list every broken target, known or not")
    args = parser.parse_args()
    site = args.site.resolve()
    if not (site / "index.html").is_file():
        sys.exit(f"{site} has no index.html; build the site first")

    broken, liquid, untitled = scan(site, args.baseurl.rstrip("/"))
    known = load_known()
    published = [name for name in UNPUBLISHED if (site / name).exists()]
    new = {target: sources for target, sources in broken.items() if target not in known}
    fixed = sorted(known - set(broken))

    if args.report:
        for target in sorted(broken, key=lambda t: (-len(broken[t]), t)):
            mark = " " if target in known else "!"
            print(f"{mark} {len(broken[target]):3}  {target}  <- {', '.join(sorted(broken[target])[:3])}")
        print(f"{len(broken)} broken targets ({len(new)} not in {KNOWN.name})")

    failures = 0
    for target, sources in sorted(new.items()):
        failures += 1
        print(f"FAIL broken link {target}  <- {', '.join(sorted(sources)[:5])}")
    for link, sources in sorted(liquid.items()):
        failures += 1
        print(f"FAIL unrendered Liquid in link {link!r}  <- {', '.join(sorted(sources)[:5])}")
    for name in published:
        failures += 1
        print(f"FAIL internal path is published: /{name} (add it to exclude: in _config.yml)")
    for rel in untitled:
        failures += 1
        print(f"FAIL page has no <title>: {rel}")
    for target in fixed:
        print(f"note {target} no longer breaks; remove it from {KNOWN.name}")

    pages = sum(1 for _ in site.rglob("*.html"))
    status = "FAILED" if failures else "ok"
    print(f"site checks {status}: {pages} pages, {len(broken)} broken targets "
          f"({len(broken) - len(new)} known legacy), {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
