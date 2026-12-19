import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/publishing"))
import sources  # noqa: E402

loaded = importlib.util.spec_from_file_location("build_stream_spec", ROOT / "scripts/publishing/build-stream-spec.py")
builder = importlib.util.module_from_spec(loaded)
loaded.loader.exec_module(builder)

ENTRY = {"repository": "babbworks/stream", "labs": ["lab-a"]}
VERSION = {"id": "v1", "label": "v1", "title": "T", "date": "2026-01-01", "summary": "S", "format": "markdown",
           "source": "spec/versions/v1.md", "related": [], "status": "draft", "labs": ["lab-a", "lab-b"],
           "release": None, "issues": [], "discussions": [], "supersedes": None}
TEXT = "# Title\n\nintro\n\n## 1. First\n\nThe first part. More.\n\n### 1.1 Sub\n\ntext\n\n## 2. Second\n\n- a\n"


class SpecBuilderTest(unittest.TestCase):
    def checkout(self, versions, files):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        (tmp / "spec/versions").mkdir(parents=True)
        (tmp / "labs").mkdir()
        (tmp / "labs/labs.csv").write_text("id,title,status\nlab-a,Lab A,open\n")
        for name, text in files.items():
            (tmp / name).write_text(text)
        (tmp / "spec/versions/index.json").write_text(
            json.dumps({"schema": 1, "default": versions[0]["id"], "versions": versions}))
        return tmp

    def compose(self, versions, files):
        return json.loads(builder.compose(self.checkout(versions, files), ENTRY))

    def test_contents_state_and_ids(self):
        data = self.compose([VERSION], {"spec/versions/v1.md": TEXT})
        v = data["versions"][0]
        self.assertEqual([p["title"] for p in v["contents"]], ["First", "Second"])
        self.assertEqual(v["contents"][0]["children"][0]["id"], "v1-s1-1")
        self.assertEqual(v["contents"][0]["summary"], "The first part.")
        self.assertIn('id="v1-s1-1"', v["html"])
        self.assertEqual(v["labs"][0]["url"], "/standards/stream/labs/lab-a/")
        self.assertIsNone(v["labs"][1]["url"])           # unpublished lab: links to the repository
        self.assertEqual(v["status_label"], "Working draft")

    def test_adding_a_version_needs_no_other_change(self):
        second = dict(VERSION, id="v2", source="spec/versions/v2.md", supersedes="v1")
        data = self.compose([second, VERSION], {"spec/versions/v1.md": TEXT, "spec/versions/v2.md": TEXT})
        by_id = {v["id"]: v for v in data["versions"]}
        self.assertEqual(by_id["v1"]["superseded_by"], "v2")
        self.assertNotEqual(by_id["v1"]["html"], by_id["v2"]["html"])    # ids are per version

    def test_relative_links_point_at_the_repository(self):
        text = TEXT + "\n[glossary](../glossary.md) [companion](v1-companion.md#part) [web](https://example.com)\n"
        data = self.compose([VERSION], {"spec/versions/v1.md": text})
        body = data["versions"][0]["html"]
        self.assertIn('href="https://github.com/babbworks/stream/blob/HEAD/spec/glossary.md"', body)
        self.assertIn('href="https://github.com/babbworks/stream/blob/HEAD/spec/versions/v1-companion.md#part"', body)
        self.assertIn('href="https://example.com"', body)

    def test_text_specs_and_escaping(self):
        v = dict(VERSION, format="text", source="spec/d.txt")
        data = self.compose([v], {"spec/d.txt": "intro\n\nENTRY GRAMMAR\n  <b>x</b>\n"})
        self.assertEqual(data["versions"][0]["contents"][0]["title"], "Entry Grammar")
        self.assertNotIn("<b>x</b>", data["versions"][0]["html"])

    def test_bad_registers_are_refused(self):
        with self.assertRaises(sources.Refused):
            self.compose([dict(VERSION, status="final")], {"spec/versions/v1.md": TEXT})
        with self.assertRaises(sources.Refused):
            self.compose([VERSION], {})

    def test_unsafe_register_values_are_refused(self):
        bad = [dict(VERSION, source="../../etc/passwd"), dict(VERSION, source="/etc/passwd"),
               dict(VERSION, id='a"b'),
               dict(VERSION, issues=[{"title": "x", "url": "javascript:alert(1)"}]),
               dict(VERSION, discussions=[{"title": "x", "url": "https://example.com/1"}]),
               dict(VERSION, related=[{"label": "x", "path": "../x"}])]
        for version in bad:
            with self.assertRaises(sources.Refused, msg=str(version)):
                self.compose([version], {"spec/versions/v1.md": TEXT})

    def test_the_committed_data_matches_a_rebuild(self):
        entry = json.loads((ROOT / "_data/sources.json").read_text())["stream"]
        stream = sources.checkout_path(entry)
        if not (stream / "spec/versions/index.json").is_file():
            self.skipTest("no Stream checkout with the register (set STREAM_REPO)")
        self.assertEqual(builder.drift(stream, ROOT, entry), [])


if __name__ == "__main__":
    unittest.main()
