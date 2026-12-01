#!/usr/bin/env python3
"""Checks for the generated STREAM Lab mini-sites (scripts/publishing/build-lab-pages.py)."""
import contextlib
import hashlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "publishing"))
spec = importlib.util.spec_from_file_location(
    "build_lab_pages", ROOT / "scripts" / "publishing" / "build-lab-pages.py")
labs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(labs)
import lab_review  # noqa: E402
import sources  # noqa: E402

LAB_ID = "2026-01-02-sample-muse"
SECTIONS = [("alpha", "Alpha section"), ("beta", "Beta section"), ("gamma", "Gamma section")]
LANDING = """# Landing: the sample

## Start here

Opening words
that wrap.

## What we found

- **First finding.** It wraps onto
a second line.
- Second finding.

## A path through the Lab

1. **Report** first.
2. **Table** second.

## Exhibits — open these first

- **The widget** (`artifacts/widget.html`) — the centre.
- **Report and table** (`evidence/REPORT.md`,
  `evidence/deep/table.csv`) — the numbers, from `make.py`.
- **Update** (`artifacts/plan.html` and `...-diagram.html`) and
  **Clay** (`artifacts/clay-*.html`) — proposals.

A closing remark about the exhibits.

## Where this touches the standard

See the footprint note.
"""


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def page_html(title):
    return f"<!doctype html><title>{title} — long suffix</title><h1>{title}</h1>"


class Fixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        self.stream, self.site = base / "stream", base / "site"
        self.lab = self.stream / "labs" / LAB_ID
        self.write_lab()

    def write_lab(self, **overrides):
        data = {"id": LAB_ID, "title": "sample", "question": "Does it <work>?",
                "author": "muse", "created": "2026-01-02", "kind": "changes",
                "base": {"commit": "a" * 40, "from": None},
                "engages": [{"ref": "section:gamma", "how": "uses"},
                            {"ref": "section:alpha", "how": "tests"},
                            {"ref": "file:docs/x.json", "how": "tests"}]}
        data.update(overrides)
        write(self.lab / "lab.json", json.dumps(data))
        write(self.lab / "README.md", "# Sample lab\n\n## Question\n\nDoes it work?\n")
        write(self.lab / "notes" / "landing.md", LANDING)
        write(self.lab / "notes" / "2026-01-02-prep-01-start.md", "# 01 — Getting started\n\nBody {{ kept }}.\n")
        write(self.lab / "notes" / "thoughts.md", "# Thoughts\n\nText.\n")
        write(self.lab / "evidence" / "REPORT.md", "# The report\n\nResult.\n")
        write(self.lab / "evidence" / "deep" / "table.csv", "a,b\n1,2\n")
        write(self.lab / "evidence" / "make.py", "print(1)\n")
        write(self.lab / "evidence" / "runs.jsonl",
              json.dumps({"id": "run-1", "time": "t", "command": ["python3", "a b.py"], "exit_code": 0}) + "\n")
        for name, title in (("widget", "The widget page"), ("plan", "The plan"),
                            ("plan-diagram", "The plan drawn"), ("clay-one", "Clay one"),
                            ("clay-two", "Clay two"), ("spare", "A spare page")):
            write(self.lab / "artifacts" / f"{name}.html", page_html(title))
        write(self.stream / "design" / "stream.json", json.dumps(
            {"sections": [{"id": i, "title": t} for i, t in SECTIONS]}))

    def entry(self, **extra):
        """The site's configuration, with every artifact reviewed as it is now."""
        reviewed = {p.relative_to(self.stream).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted((self.lab / "artifacts").glob("*")) if p.is_file()}
        return {"repository": "babbworks/stream", "labs": [LAB_ID],
                "reviewed_artifacts": reviewed, **extra}

    def build(self, entry=None):
        with contextlib.redirect_stderr(io.StringIO()):
            return labs.build_labs(self.stream, self.site, entry or self.entry())

    def text(self, relative=""):
        path = self.site / "standards" / "stream" / "labs" / LAB_ID / relative / "index.html"
        return path.read_text(encoding="utf-8")

    def soup(self, relative=""):
        return BeautifulSoup(self.text(relative), "html.parser")

    def row(self):
        return self.build()[1][0]


class MarkdownTests(unittest.TestCase):
    def test_a_wrapped_list_item_stays_in_its_item(self):
        out = BeautifulSoup(labs.md_to_html("- one\nwraps\n- two\n"), "html.parser")
        self.assertEqual([li.get_text() for li in out.select("ul li")], ["one wraps", "two"])
        self.assertEqual(out.find_all("p"), [])

    def test_a_numbered_list_is_ordered_and_keeps_its_start(self):
        out = BeautifulSoup(labs.md_to_html("3. three\n   more\n4. four\n"), "html.parser")
        self.assertEqual(out.ol["start"], "3")
        self.assertEqual([li.get_text() for li in out.select("ol li")], ["three more", "four"])

    def test_bold_may_contain_code(self):
        self.assertIn("<strong><code>a*b</code> holds</strong>", labs.md_to_html("**`a*b` holds**"))

    def test_consecutive_quote_lines_form_one_quote(self):
        out = BeautifulSoup(labs.md_to_html("> one\n> two\n"), "html.parser")
        self.assertEqual(len(out.find_all("blockquote")), 1)

    def test_a_link_that_could_run_script_becomes_plain_text(self):
        for href in ("javascript:alert`1`", "JavaScript:alert", " javascript:alert", "java\tscript:alert",
                     "data:text/html,x", "vbscript:x", "file:///etc/hosts"):
            with self.subTest(href=href):
                out = BeautifulSoup(labs.md_to_html(f"see [here]({href}) now"), "html.parser")
                self.assertIsNone(out.a)
                self.assertIn("see here", out.get_text())

    def test_web_mail_and_relative_links_are_kept(self):
        for href in ("https://example.com/a", "HTTP://example.com", "mailto:a@example.com",
                     "#part", "/standards/", "../notes/a.md", "./a:b.md", "a.md#x:y"):
            with self.subTest(href=href):
                out = BeautifulSoup(labs.md_to_html(f"[here]({href})"), "html.parser")
                self.assertEqual(out.a["href"], href)


class CatalogueTests(Fixture):
    def test_the_row_carries_the_card_details(self):
        row = self.row()
        self.assertEqual(row["title"], "Sample lab")
        self.assertEqual(row["date_label"], "2 Jan 2026")
        self.assertEqual(row["author"], "Muse")
        self.assertEqual(row["counts"], {"exhibits": 5, "materials": 4, "runs": 1, "pages": 6})
        self.assertEqual(row["touched"], 2)
        self.assertEqual([(c["id"], c["relation"]) for c in row["footprint"]],
                         [("alpha", "tests"), ("beta", ""), ("gamma", "uses")])
        self.assertFalse(row["footprint_proposed"])

    def test_the_owner_is_not_named(self):
        self.write_lab(author="peers8862")
        self.assertEqual(self.row()["author"], "")

    def test_a_footprint_note_stands_in_as_proposed_when_nothing_is_recorded(self):
        self.write_lab(engages=[])
        write(self.lab / "notes" / "standard-footprint.md",
              "# Footprint\n\n## Section rows (proposed)\n\n- **changes** `beta` — new\nnames.\n"
              "- **uses** `unknown` — ignored.\n")
        row = self.row()
        self.assertTrue(row["footprint_proposed"])
        self.assertEqual([c["relation"] for c in row["footprint"]], ["", "changes", ""])

    def test_the_title_falls_back_to_the_lab_json_slug(self):
        self.write_lab(title="small-test")
        (self.lab / "README.md").unlink()
        self.assertEqual(self.row()["title"], "Small test")


class SubsiteTests(Fixture):
    def test_every_page_has_the_lab_tabs_with_the_current_one_marked(self):
        self.build()
        for relative, current in (("", "Overview"), ("exhibits", "Exhibits"), ("standard", "In the standard"),
                                  ("materials", "Materials"), ("materials/notes-thoughts", "Materials"),
                                  ("record", "Record")):
            with self.subTest(page=relative):
                nav = self.soup(relative).select_one("nav.lab-tabs")
                marked = nav.select('a[aria-current="page"]')
                self.assertEqual([a.find(string=True).strip() for a in marked], [current])
                self.assertEqual(len(nav.select("a")), 5)

    def test_pages_are_not_run_through_liquid(self):
        self.build()
        text = self.text("materials/notes-2026-01-02-prep-01-start")
        self.assertIn("render_with_liquid: false", text.split("---")[1])
        self.assertIn("{{ kept }}", text)

    def test_the_question_is_escaped(self):
        self.build()
        self.assertIn("Does it &lt;work&gt;?", self.text())

    def test_the_overview_embeds_nothing_and_links_each_exhibit(self):
        self.build()
        page = self.soup()
        self.assertEqual(page.find_all("iframe"), [])
        links = [a["href"] for a in page.select(".lab-exhibit-index a")]
        self.assertEqual(links[:2], ["exhibits/#the-widget", "exhibits/#report-and-table"])
        self.assertEqual(len(page.select("ol li")), 2)
        self.assertNotIn("Generated by", page.get_text())


class ExhibitTests(Fixture):
    def tabs(self):
        self.build()
        return self.soup("exhibits")

    def test_tabs_follow_the_landing_note_then_the_pages_it_leaves_out(self):
        page = self.tabs()
        labels = [t.get_text(strip=True) for t in page.select(".lab-rail [role=tab]")]
        self.assertEqual(labels, ["The widget", "Report and table", "Update", "Clay", "More pages"])
        self.assertIn("A closing remark about the exhibits.", page.get_text())

    def test_shorthand_and_wildcards_resolve_to_files(self):
        page = self.tabs()
        frames = lambda tab: [f["data-src"] for f in page.select(f"#panel-{tab} iframe")]
        self.assertEqual(frames("update"), ["../artifacts/plan.html", "../artifacts/plan-diagram.html"])
        self.assertEqual(frames("clay"), ["../artifacts/clay-one.html", "../artifacts/clay-two.html"])
        self.assertEqual(frames("more-pages"), ["../artifacts/spare.html"])

    def test_frames_wait_for_their_tab(self):
        page = self.tabs()
        self.assertTrue(page.find_all("iframe"))
        self.assertFalse([f for f in page.find_all("iframe") if f.get("src")])

    def test_an_exhibit_page_may_save_files_and_ask_to_confirm(self):
        # The verb tables export the reader's version and confirm before clearing it.
        frames = self.tabs().find_all("iframe")
        self.assertTrue(frames)
        for frame in frames:
            self.assertEqual(sorted(frame["sandbox"] if isinstance(frame["sandbox"], list) else frame["sandbox"].split()),
                             ["allow-downloads", "allow-modals", "allow-same-origin", "allow-scripts"])

    def test_reports_are_shown_in_place_and_code_is_linked(self):
        panel = self.tabs().select_one("#panel-report-and-table")
        self.assertIn("Result.", panel.get_text())
        self.assertTrue(panel.find("table"))
        self.assertEqual([b.get_text(strip=True) for b in panel.select(".lab-files [role=tab]")],
                         ["The report", "Table"])
        self.assertTrue(panel.select_one(
            f'a[href="https://github.com/babbworks/stream/blob/main/labs/{LAB_ID}/evidence/make.py"]'))

    def test_a_path_outside_the_lab_is_never_shown(self):
        write(self.stream / "secret.md", "# Secret\n\nhidden-text\n")
        write(self.lab / "notes" / "landing.md",
              "## Exhibits\n\n- **Out** (`../../secret.md`) — no.\n- **In** (`artifacts/widget.html`) — yes.\n")
        page = self.tabs()
        self.assertNotIn("hidden-text", page.get_text())
        self.assertEqual(page.select(".lab-rail [role=tab]")[0].get_text(strip=True), "In")

    def test_without_a_landing_list_each_page_gets_a_tab(self):
        (self.lab / "notes" / "landing.md").unlink()
        labels = [t.get_text(strip=True) for t in self.tabs().select(".lab-rail [role=tab]")]
        self.assertEqual(labels, ["Clay one", "Clay two", "The plan drawn", "The plan",
                                  "A spare page", "The widget page"])

    def test_a_lab_with_nothing_to_show_has_no_exhibits_tab(self):
        for folder in ("artifacts", "evidence"):
            for path in sorted((self.lab / folder).rglob("*"), reverse=True):
                path.unlink() if path.is_file() else path.rmdir()
        (self.lab / "notes" / "landing.md").unlink()
        self.build()
        self.assertFalse((self.site / "standards/stream/labs" / LAB_ID / "exhibits/index.html").exists())
        self.assertNotIn("Exhibits", self.soup().select_one("nav.lab-tabs").get_text())


class MaterialAndRecordTests(Fixture):
    def test_materials_are_grouped_and_named_from_their_headings(self):
        self.build()
        page = self.soup("materials")
        groups = {g.h2.get_text(): [a.get_text() for a in g.select("a")]
                  for g in page.select(".lab-material-group")}
        self.assertEqual(groups, {"Reports": ["The report"], "Tables": ["Table"],
                                  "Notes": ["Thoughts"], "Preparation notes": ["01 — Getting started"]})

    def test_a_material_page_keeps_its_address_and_shows_one_title(self):
        self.build()
        page = self.soup("materials/evidence-REPORT")
        self.assertEqual([h.get_text() for h in page.find_all("h1")], ["The report"])
        self.assertTrue(page.select_one('.lab-side a[aria-current="page"]'))

    def test_relative_links_in_a_report_lead_somewhere(self):
        write(self.lab / "evidence" / "REPORT.md",
              "# The report\n\n[code](make.py) [table](deep/table.csv) "
              "[gone](nope.md) [out](../../../../etc/hosts) [web](https://example.com/a) [here](#x)\n")
        self.build()
        for relative in ("materials/evidence-REPORT", "exhibits"):
            with self.subTest(page=relative):
                scope = self.soup(relative).select_one(".lab-material, .lab-report")
                links = {a.get_text(): a["href"] for a in scope.select("p a")
                         if a.get_text() in ("code", "table", "gone", "out", "web", "here")}
                self.assertEqual(links, {
                    "code": f"https://github.com/babbworks/stream/blob/main/labs/{LAB_ID}/evidence/make.py",
                    "table": f"/standards/stream/labs/{LAB_ID}/materials/evidence-table/",
                    "web": "https://example.com/a", "here": "#x"})
                self.assertIn("gone", scope.get_text())

    def test_the_site_config_can_retitle_a_material(self):
        self.build(self.entry(titles={LAB_ID: {"notes-thoughts": "Later thoughts"}}))
        self.assertEqual(self.soup("materials/notes-thoughts").h1.get_text(), "Later thoughts")
        self.assertIn("Later thoughts", self.soup("materials").get_text())
        self.assertNotIn(">Thoughts<", self.text("materials/evidence-REPORT"))

    def test_the_record_shows_a_command_as_typed(self):
        self.build()
        self.assertIn("python3 'a b.py'", self.soup("record").get_text())
        self.assertEqual(len(self.soup("record").find_all("h1")), 1)

    def test_a_second_build_is_identical(self):
        self.build()
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(labs.drift(self.stream, self.site, self.entry()), [])
    def test_a_file_name_cannot_add_markup(self):
        write(self.lab / "notes" / 'a"><img src=x onerror=y>.md', "# Odd\n\nText.\n")
        self.build()
        for relative in ("materials", "materials/notes-thoughts", "materials/notes-2026-01-02-prep-01-start"):
            with self.subTest(page=relative):
                self.assertEqual(self.soup(relative).find_all("img"), [])


class ReviewTests(Fixture):
    """A file a browser could run is published only after someone has read it."""

    def name(self, file):
        return f"labs/{LAB_ID}/artifacts/{file}"

    def refusal(self, entry):
        with self.assertRaises(sources.Refused) as caught:
            self.build(entry)
        self.assertFalse(self.site.exists(), "nothing may be written")
        return str(caught.exception)

    def test_unreviewed_pages_stop_the_build_and_are_all_named(self):
        message = self.refusal({"repository": "babbworks/stream", "labs": [LAB_ID]})
        for file in ("widget.html", "plan.html", "spare.html"):
            self.assertIn(self.name(file), message)
        self.assertIn("scripts/babb-home review stream", message)

    def test_a_page_changed_after_review_is_refused(self):
        entry = self.entry()
        write(self.lab / "artifacts" / "widget.html", "<script>changed()</script>")
        message = self.refusal(entry)
        self.assertIn(self.name("widget.html"), message)
        self.assertNotIn(self.name("plan.html"), message)

    def test_plain_data_needs_no_review(self):
        entry = self.entry()
        write(self.lab / "artifacts" / "artifacts.md", "# Index\n")
        write(self.lab / "artifacts" / "table.csv", "a,b\n")
        self.build(entry)

    def test_anything_else_needs_review(self):
        for file, text in (("a.js", "x()"), ("a.svg", "<svg/>"), ("A.HTM", "<p>"), ("noext", "x"),
                           ("a.txt", "---\npermalink: /x.html\n---\n<script></script>"),
                           ("b.md", "\ufeff---\n---\n<script></script>")):
            with self.subTest(file=file):
                entry = self.entry()
                write(self.lab / "artifacts" / file, text)
                self.assertIn(self.name(file), self.refusal(entry))
                (self.lab / "artifacts" / file).unlink()

    def test_a_link_anywhere_in_a_lab_is_refused(self):
        write(self.stream.parent / "private.txt", "private")
        for place in ("artifacts/leak.txt", "notes/leak.md", "evidence/deep/leak.csv"):
            with self.subTest(place=place):
                link = self.lab / place
                link.symlink_to(self.stream.parent / "private.txt")
                self.assertIn("symbolic link", self.refusal(self.entry()))
                link.unlink()


class ReviewCommandTests(Fixture):
    def setUp(self):
        super().setUp()
        write(self.lab / "artifacts" / "widget.html",
              '<button onclick="go()">x</button><script>fetch("https://x.example/a")</script>')
        self.config = self.site / "_data" / "sources.json"
        write(self.config, json.dumps({"stream": {
            "repository": "babbworks/stream", "branch": "main", "checkout_env": "UNSET_REPO",
            "checkout": str(self.stream), "files": [], "labs": [LAB_ID]}}))

    def review(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = lab_review.main(["stream", *args], root=self.site)
        return code, out.getvalue()

    def reviewed(self):
        return json.loads(self.config.read_text())["stream"].get("reviewed_artifacts", {})

    def test_pending_pages_are_listed_with_what_to_look_for(self):
        code, out = self.review()
        self.assertEqual(code, 1)
        lines = out.splitlines()
        line = lines[next(i for i, l in enumerate(lines) if "widget.html" in l) + 1]
        self.assertIn("1 script", line)
        self.assertIn("1 inline handler", line)
        self.assertIn("https://x.example", out)
        self.assertEqual(self.reviewed(), {})

    def test_approving_records_only_the_named_page(self):
        code, out = self.review("--approve", f"labs/{LAB_ID}/artifacts/widget.html")
        self.assertEqual(list(self.reviewed()), [f"labs/{LAB_ID}/artifacts/widget.html"], out)
        self.assertEqual(code, 1, "others are still waiting")

    def test_nothing_waiting_after_all_are_approved(self):
        paths = [f"labs/{LAB_ID}/artifacts/{p.name}" for p in (self.lab / "artifacts").glob("*.html")]
        code, out = self.review("--approve", *paths)
        self.assertEqual(code, 0, out)
        self.assertIn("nothing waiting", self.review()[1])
        entry = json.loads(self.config.read_text())["stream"]
        self.build(entry)

    def test_an_unknown_path_records_nothing(self):
        code, out = self.review("--approve", f"labs/{LAB_ID}/artifacts/widget.html", "labs/none.html")
        self.assertEqual(code, 2)
        self.assertIn("labs/none.html", out)
        self.assertEqual(self.reviewed(), {})


if __name__ == "__main__":
    unittest.main()
