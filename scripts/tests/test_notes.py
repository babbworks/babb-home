#!/usr/bin/env python3
"""Checks for the notes hub, the shared footer and native (on-site) notes.

The built-site checks read BABB_SITE (default _site): run `bundle exec jekyll build` first.
"""
import contextlib
import importlib.util
import io
import os
import json
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
SITE = Path(os.environ.get("BABB_SITE", str(ROOT / "_site"))).resolve()
sys.path.insert(0, str(ROOT / "scripts" / "publishing"))
import native_notes  # noqa: E402

ROWS = json.loads((ROOT / "_data/telegraph/posts.json").read_text())
LIVE = [r for r in ROWS if r["status"] == "live"]
CATALOG = yaml.safe_load((ROOT / "_data/catalog.yml").read_text())["items"]
FOCUS = {"heavymap", "assemble"}


def soup(url):
    path = SITE / url.split("?")[0].split("#")[0].lstrip("/")
    if path.is_dir():
        path = path / "index.html"
    return BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")


def exists(url):
    path = SITE / url.split("?")[0].split("#")[0].lstrip("/")
    return path.is_file() or (path / "index.html").is_file()


class HubTests(unittest.TestCase):
    def rows(self, url="/notes/"):
        return soup(url).select(".note-row")

    def test_every_live_note_is_listed_once_and_opens(self):
        links = [row.a["href"] for row in self.rows()]
        self.assertEqual(len(links), len(LIVE))
        self.assertEqual(len(set(links)), len(links))
        for link in links:
            with self.subTest(link=link):
                self.assertTrue(exists(link) or link.startswith("https://telegra.ph/"))

    def test_notes_run_newest_first(self):
        dates = [row.time["datetime"] for row in self.rows()]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_each_section_with_notes_has_a_filter_with_its_count(self):
        page = soup("/notes/")
        found = {a["data-value"]: int(a.span.get_text()) for a in page.select('.notes-filter[data-key="section"]')}
        self.assertEqual(page.select_one('.notes-filter[data-key="all"] span').get_text(), str(len(LIVE)))
        expected = {}
        for row in LIVE:
            expected[row["section"]] = expected.get(row["section"], 0) + 1
        self.assertEqual(found, expected)
        self.assertIn("company", found)

    def test_the_header_is_just_the_title(self):
        header = soup("/notes/").select_one(".notes-head")
        self.assertEqual(header.h1.get_text(strip=True), "Notes")
        self.assertEqual(header.find_all("p"), [])

    def test_each_section_page_lists_its_own_notes(self):
        for url, section in (("/workwarrior/field-notes/", "workwarrior"),):
            with self.subTest(section=section):
                expected = sum(r["section"] == section for r in LIVE)
                self.assertGreater(expected, 0)
                self.assertEqual(len(self.rows(url)), expected)

    def test_every_section_notes_page_uses_the_one_template(self):
        addresses = {"stream": "/standards/stream/notes/", "outstack": "/standards/outstack/notes/",
                     "workwarrior": "/workwarrior/field-notes/", "clarkware": "/products/clarkware/notes/",
                     "works": "/standards/works/notes/"}
        for section, url in addresses.items():
            with self.subTest(section=section):
                page = soup(url)
                hubs = page.select(".notes-hub[data-notes-hub]")
                self.assertEqual(len(hubs), 1)
                self.assertEqual(hubs[0]["data-scope"], section)
                head = hubs[0].select_one(".notes-head")
                self.assertEqual(head.h1.get_text(strip=True), "Notes")
                self.assertTrue(head.select_one('a[href="/notes/"]'))
                self.assertEqual(len(page.select(".note-row")), sum(r["section"] == section for r in LIVE))
                self.assertEqual(page.select(".stream-notes-grid li, .ptitle"), [])

    def test_a_section_filters_by_category_and_series(self):
        page = soup("/standards/stream/notes/")
        mine = [r for r in LIVE if r["section"] == "stream"]
        for key in ("category", "series"):
            with self.subTest(key=key):
                found = {a["data-value"]: int(a.span.get_text())
                         for a in page.select(f'.notes-filter[data-key="{key}"][data-value]') if a["data-value"]}
                expected = {}
                for row in mine:
                    if row.get(key):
                        expected[row[key]] = expected.get(row[key], 0) + 1
                self.assertEqual(found, expected)
        for row in page.select(".note-row"):
            self.assertTrue(row["data-category"])

    def test_a_section_without_notes_says_so_and_links_to_all(self):
        page = soup("/products/clarkware/notes/")
        self.assertIn("No notes about Clarkware yet", page.main.get_text())
        self.assertTrue(page.main.select_one('a[href="/notes/"]'))

    def test_the_reader_is_given_only_telegraph_notes(self):
        posts = json.loads(soup("/notes/").select_one("[data-reader]")["data-posts"])
        self.assertTrue(posts)
        self.assertFalse([p for p in posts if p.get("source") == "native"])

    def test_the_site_feed_carries_every_note(self):
        ns = {"a": "http://www.w3.org/2005/Atom"}
        feed = ET.parse(SITE / "feed.xml").getroot()
        entries = feed.findall("a:entry", ns)
        links = [entry.find("a:link", ns).get("href") for entry in entries]
        self.assertTrue(all(link.startswith("https://") for link in links))
        self.assertEqual(len(links), len(set(links)))
        listed = {row.a["href"] for row in soup("/notes/").select(".note-row")}
        self.assertEqual({link.removeprefix("https://www.babb.tel") for link in links}, listed)
        dates = [entry.find("a:updated", ns).text for entry in entries]
        self.assertEqual(dates, sorted(dates, reverse=True))

    def test_there_is_one_feed_and_pages_point_to_it(self):
        self.assertFalse((SITE / "notes/feed.xml").exists())
        page = soup("/notes/")
        feeds = {a["href"] for a in page.select('a[href$="feed.xml"], link[type="application/atom+xml"]')}
        self.assertEqual({f.removeprefix("https://www.babb.tel") for f in feeds}, {"/feed.xml"})


class FooterTests(unittest.TestCase):
    PAGES = ("/", "/standards/stream/", "/products/clarkware/", "/about/", "/standards/stream/labs/")

    def test_every_kind_of_page_has_the_one_footer(self):
        for url in self.PAGES:
            with self.subTest(page=url):
                page = soup(url)
                self.assertEqual(len(page.select("footer.site-foot")), 1)
                self.assertEqual(page.select("footer.colophon, footer.bn-photo-footer"), [])

    def test_products_and_standards_come_from_the_catalogue(self):
        foot = soup("/").select_one("footer.site-foot")
        for heading, families in (("products", {"product"}), ("standards", {"standard", "protocol"})):
            with self.subTest(column=heading):
                links = [a["href"] for a in foot.select(f'[data-column="{heading}"] a')]
                self.assertEqual(links, [i["path"] for i in CATALOG
                                         if i["family"] in families and i["id"] not in FOCUS])

    def test_the_mill_photo_is_the_backdrop_behind_the_links(self):
        scene = soup("/").select_one("footer.site-foot .foot-scene")
        self.assertIn("mktgspace-steel-mill-hamilton.webp", scene.select_one(".foot-photo img")["src"])
        self.assertTrue(scene.select_one(".foot-columns"))
        self.assertTrue(scene.select_one(".foot-base"))

    def test_focus_stays(self):
        links = [a["href"] for a in soup("/").select('footer [data-column="focus"] a')]
        self.assertEqual(links, ["/products/heavymap/", "/products/assemble/"])

    def test_every_footer_link_resolves(self):
        for a in soup("/").select("footer.site-foot a[href^='/']"):
            with self.subTest(link=a["href"]):
                self.assertTrue(exists(a["href"]))

    def test_latest_notes_follow_the_section(self):
        newest = soup("/").select("footer .foot-note")
        # Outside a section: the newest note of each recently active section.
        newest_by_section = {}
        for row in sorted(LIVE, key=lambda r: r["date"], reverse=True):
            newest_by_section.setdefault(row["section"], row["date"])
        self.assertEqual([n.time["datetime"] for n in newest],
                         sorted(newest_by_section.values(), reverse=True)[:3])
        self.assertEqual(len({n.select_one(".foot-from").get_text() for n in newest}), 3)
        inside = soup("/workwarrior/").select_one("footer .foot-latest")
        self.assertIn("Workwarrior", inside.h2.get_text())
        self.assertEqual({n.a["href"].split("/")[1] for n in inside.select(".foot-note")}, {"workwarrior"})

    def test_notes_pages_do_not_repeat_the_latest_notes(self):
        for url in ("/notes/", "/standards/stream/notes/"):
            with self.subTest(page=url):
                self.assertIsNone(soup(url).select_one("footer .foot-latest"))


class NativeRegisterTests(unittest.TestCase):
    def test_every_native_row_matches_its_page(self):
        native = [r for r in ROWS if r.get("source") == "native"]
        self.assertTrue(native)
        self.assertEqual(native_notes.problems(ROOT), [])


class RegisterCommandTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.write("_data/telegraph/posts.json", "[]\n")
        self.write("_data/telegraph/taxonomy.json",
                   json.dumps({"categories": [{"id": "making"}], "sections": {"company": {}}}))
        self.write("_data/catalog.yml", "items:\n  - id: stream\n")
        self.note()

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def note(self, **changes):
        front = {"layout": "note", "title": "Hello", "date": "2026-12-01", "excerpt": "A short line.",
                 "category": "making", "permalink": "/notes/hello/", **changes}
        body = yaml.safe_dump({k: v for k, v in front.items() if v is not None}, sort_keys=False)
        self.write("notes/hello.md", f"---\n{body}---\nText.\n")

    def run_command(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = native_notes.main(list(args), root=self.root)
        return code, out.getvalue()

    def rows(self):
        return json.loads((self.root / "_data/telegraph/posts.json").read_text())

    def test_a_note_without_a_section_is_a_company_note(self):
        code, out = self.run_command("register", "notes/hello.md")
        self.assertEqual(code, 0, out)
        row = self.rows()[0]
        self.assertEqual((row["section"], row["source"], row["local_url"], row["date"], row["status"]),
                         ("company", "native", "/notes/hello/", "2026-12-01", "live"))
        self.assertRegex(row["id"], r"^bn-[0-9a-f]{12}$")
        self.assertEqual(native_notes.problems(self.root), [])

    def test_registering_again_updates_the_same_row(self):
        self.run_command("register", "notes/hello.md")
        first = self.rows()[0]["id"]
        self.note(title="Hello again")
        self.assertTrue(native_notes.problems(self.root))
        self.run_command("register", "notes/hello.md")
        self.assertEqual([(r["id"], r["title"]) for r in self.rows()], [(first, "Hello again")])
        self.assertEqual(native_notes.problems(self.root), [])

    def test_missing_or_unknown_details_are_refused(self):
        for change, word in (({"excerpt": None}, "excerpt"), ({"permalink": None}, "permalink"),
                             ({"category": "gossip"}, "category"), ({"section": "nowhere"}, "section"),
                             ({"date": "soon"}, "date")):
            with self.subTest(change=change):
                self.note(**change)
                code, out = self.run_command("register", "notes/hello.md")
                self.assertEqual(code, 1)
                self.assertIn(word, out)
                self.assertEqual(self.rows(), [])

    def test_a_file_outside_the_site_is_refused(self):
        code, _ = self.run_command("register", "../elsewhere.md")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
