"""Checks for standards Design pages. Run after `bundle exec jekyll build`."""
import json
import os
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STREAM_REPO = Path(os.environ.get("STREAM_REPO", str(Path.home() / "make" / "stream")))
INDEX = ROOT / "_data" / "design" / "stream.json"
SITE = Path(os.environ.get("BABB_SITE", str(ROOT / "_site"))).resolve()
PAGE = SITE / "standards" / "stream" / "design" / "index.html"
PARTS = {"genesis", "fundamentals", "elements", "critical", "open"}
VERSIONS = {"v0a", "adopted", None}
STATES = {"open", "proposed", None}
PREVIEW = ROOT / "_preview" / "standards" / "stream"
KINDS = {"math", "logic", "grammar", "definition", "question"}


def index():
    return json.loads(INDEX.read_text(encoding="utf-8"))


def section_file(section_id):
    return ROOT / "_design" / "stream" / f"{section_id}.md"


def cli(*args):
    return subprocess.run(["scripts/babb-home", "-q", *args], cwd=ROOT, capture_output=True, text=True)


def design_html():
    page = PAGE.read_text(encoding="utf-8")
    return page[page.index("<!-- design:start -->"):page.index("<!-- design:end -->")]


class IndexTests(unittest.TestCase):
    def test_sections_are_well_formed(self):
        sections = index()["sections"]
        ids = [s["id"] for s in sections]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(sections), 15)
        for s in sections:
            self.assertIn(s["part"], PARTS, s["id"])
            self.assertNotIn("standing", s, s["id"])
            self.assertIn(s["version"], VERSIONS, s["id"])
            self.assertIn(s["state"], STATES, s["id"])
            self.assertTrue(s["version"] or s["state"], s["id"])
            basis = s["basis"]
            self.assertTrue(basis.get("owner") or (basis.get("source") in s["sources"] and basis.get("quote")), s["id"])
            self.assertTrue(s["sources"] and s["commit"], s["id"])

    def test_published_sections_have_a_plain_opening(self):
        published = [s for s in index()["sections"] if s["published"]]
        self.assertTrue(published)
        for s in published:
            text = section_file(s["id"]).read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n---\n"), s["id"])
            self.assertIn("{: .plain}", text, s["id"])
            self.assertIn("### Open questions", text, s["id"])
            self.assertTrue(s["commit"] and s["changes"], s["id"])

    @unittest.skipUnless((STREAM_REPO / ".git").exists(), "no local Stream clone")
    def test_sources_exist_on_default_branch(self):
        for s in index()["sections"]:
            for path in s["sources"]:
                found = subprocess.run(["git", "-C", str(STREAM_REPO), "cat-file", "-e", f"origin/main:{path.rstrip('/')}"])
                self.assertEqual(found.returncode, 0, f"{s['id']}: {path}")


    @unittest.skipUnless((STREAM_REPO / ".git").exists(), "no local Stream clone")
    def test_basis_quotes_are_in_their_sources(self):
        for s in index()["sections"]:
            basis = s["basis"]
            if basis.get("owner"):
                continue
            text = subprocess.run(["git", "-C", str(STREAM_REPO), "show", f"origin/main:{basis['source']}"], capture_output=True, text=True, check=True).stdout
            flat = lambda value: " ".join(re.sub(r"(?m)^\s*>\s?", "", value).replace("*", "").split())
            self.assertIn(flat(basis["quote"]), flat(text), s["id"])

    def test_version_names_agree(self):
        data = index()
        declared = set(json.loads((ROOT / "_data" / "design_schema.json").read_text(encoding="utf-8"))["versions"])
        listed = {version["id"] for version in data["versions"]}
        self.assertIn(data["current"], listed)
        self.assertLessEqual(listed, declared)
        for s in data["sections"]:
            marks = re.findall(r'data-version="([^"]*)"', section_file(s["id"]).read_text(encoding="utf-8"))
            self.assertLessEqual(set(marks), declared, s["id"])
            self.assertLessEqual(set(marks) - {"adopted", "none"}, listed, s["id"])

    def test_version_bundle_lists_critical_and_supporting_documents(self):
        bundle = index()["versions"][0]
        self.assertEqual(bundle["id"], index()["current"])
        self.assertEqual({d["role"] for d in bundle["documents"]}, {"critical", "supporting"})


@unittest.skipUnless((PREVIEW / "logic.json").exists(), "build the preview first")
class PreviewTests(unittest.TestCase):
    def elements(self):
        return json.loads((PREVIEW / "logic.json").read_text(encoding="utf-8"))["elements"]

    def test_every_section_is_written_and_shown(self):
        page = (PREVIEW / "design" / "index.html").read_text(encoding="utf-8")
        for s in index()["sections"]:
            self.assertIn(f'id="{s["id"]}"', page)
            text = section_file(s["id"]).read_text(encoding="utf-8")
            self.assertIn("{: .plain}", text, s["id"])
            self.assertNotIn("TODO", text, s["id"])

    def test_elements_are_ordered_from_primitives_and_all_placed(self):
        seen = set()
        for element in self.elements():
            self.assertIn(element["kind"], KINDS)
            self.assertTrue(element["placed"], element["id"])
            self.assertTrue(set(element["from"]) <= seen, element["id"])
            seen.add(element["id"])

    def test_the_chain_starts_from_the_postulates(self):
        elements = self.elements()
        self.assertEqual(elements[0]["id"], "relativity-of-data-postulates")
        self.assertEqual(sorted(e["id"] for e in elements if not e["from"]),
                         ["kernel-identity-identity", "relativity-of-data-postulates"])

    def test_every_question_says_what_it_is_about(self):
        self.assertEqual([e["id"] for e in self.elements() if e["kind"] == "question" and not e["from"]], [])

    def test_every_equation_has_context(self):
        self.assertEqual([e["id"] for e in self.elements() if e["kind"] == "math" and not e["before"]], [])

    def test_element_links_reach_anchors_on_the_page(self):
        page = (PREVIEW / "design" / "index.html").read_text(encoding="utf-8")
        for element in self.elements():
            self.assertIn(f'id="{element["id"]}"', page)
            self.assertTrue(element["url"].endswith("#" + element["id"]))

    def test_preview_ids_are_unique_and_sources_follow_default_branch(self):
        page = (PREVIEW / "design" / "index.html").read_text(encoding="utf-8")
        ids = re.findall(r'\sid="([^"]+)"', page)
        self.assertEqual(sorted({i for i in ids if ids.count(i) > 1}), [])
        links = re.findall(r'href="https://github\.com/babbworks/stream/([^"]+)"', page)
        self.assertEqual([l for l in links if not l.startswith(("blob/HEAD/", "tree/HEAD/", "issues/"))], [])


class PageTests(unittest.TestCase):
    def test_only_published_sections_appear(self):
        html = design_html()
        for s in index()["sections"]:
            present = f'id="{s["id"]}"' in html
            self.assertEqual(present, bool(s["published"]), s["id"])
            self.assertEqual(f'href="#{s["id"]}"' in html, bool(s["published"]), s["id"])

    def test_ids_are_unique(self):
        ids = re.findall(r'\sid="([^"]+)"', PAGE.read_text(encoding="utf-8"))
        self.assertEqual(sorted({i for i in ids if ids.count(i) > 1}), [])

    def test_maths_is_converted_and_nothing_loads_from_elsewhere(self):
        html = design_html()
        self.assertNotIn("$$", html)
        self.assertIn("\\[", html)
        self.assertIn("/assets/katex/katex.min.js", html)
        self.assertEqual(re.findall(r'<(?:script|link|img|iframe)[^>]+(?:src|href)="(?:https?:)?//[^"]+', html), [])

    def test_source_links_follow_the_default_branch(self):
        links = re.findall(r'href="https://github\.com/babbworks/stream/([^"]+)"', design_html())
        self.assertTrue(links)
        self.assertEqual([l for l in links if not l.startswith(("blob/HEAD/", "tree/HEAD/"))], [])


class CliTests(unittest.TestCase):
    def test_guide_prints_rules(self):
        out = cli("guide", "design")
        self.assertEqual(out.returncode, 0, out.stderr)
        for word in ("In plain terms", "proposed", "Review procedure"):
            self.assertIn(word, out.stdout)

    def test_guide_lists_the_index(self):
        out = cli("guide", "design", "stream")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("design/stream/entry-grammar.md", out.stdout)
        self.assertIn("spec/kernel.descriptor", out.stdout)

    def test_start_guide_still_works(self):
        self.assertIn("Blocks, in order", cli("guide").stdout)


if __name__ == "__main__":
    unittest.main()
