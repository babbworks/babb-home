"""Checks for pulling content from source repositories (_data/sources.json)."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "publishing"))
import sources  # noqa: E402

SOURCE = {
    "repository": "babbworks/stream",
    "branch": "main",
    "checkout_env": "STREAM_REPO",
    "checkout": "~/make/stream",
    "files": [
        {"from": "design/stream.json", "to": "_data/design/stream.json"},
        {"from": "design/stream", "to": "_design/stream", "match": "*.md"},
        {"from": "design/schema.json", "to": "_data/design_schema.json", "optional": True},
    ],
}


def git(directory, *args):
    return subprocess.run(["git", "-C", str(directory), "-c", "user.name=t", "-c", "user.email=t@invalid", *args],
                          check=True, capture_output=True, text=True).stdout.strip()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class Fixture(unittest.TestCase):
    """An upstream repository, a checkout of it and an empty website root."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.upstream, self.checkout, self.site = base / "upstream", base / "checkout", base / "site"
        write(self.upstream / "design/stream.json", "{}\n")
        write(self.upstream / "design/stream/one.md", "one\n")
        git(base, "init", "-q", "-b", "main", str(self.upstream))
        git(self.upstream, "add", "-A")
        git(self.upstream, "commit", "-q", "-m", "first")
        git(base, "clone", "-q", str(self.upstream), str(self.checkout))
        write(self.site / "_data/sources.json", json.dumps({"stream": SOURCE}))

    def run_sync(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = sources.main(["stream", str(self.checkout), *args], root=self.site)
        return code, out.getvalue() + err.getvalue()

    def recorded(self):
        path = self.site / "_data/source_revisions.json"
        return json.loads(path.read_text()) if path.exists() else {}


class SyncTests(Fixture):
    def test_sync_copies_files_and_records_the_revision(self):
        code, out = self.run_sync()
        self.assertEqual(code, 0, out)
        self.assertEqual((self.site / "_design/stream/one.md").read_text(), "one\n")
        self.assertEqual(self.recorded()["stream"], git(self.checkout, "rev-parse", "HEAD"))

    def test_an_optional_file_is_copied_once_the_source_has_it(self):
        self.run_sync()
        self.assertFalse((self.site / "_data/design_schema.json").exists())
        write(self.upstream / "design/schema.json", "[]\n")
        git(self.upstream, "add", "-A")
        git(self.upstream, "commit", "-q", "-m", "schema")
        git(self.checkout, "pull", "-q")
        code, out = self.run_sync()
        self.assertEqual(code, 0, out)
        self.assertEqual((self.site / "_data/design_schema.json").read_text(), "[]\n")

    def test_refuses_a_checkout_behind_its_repository(self):
        write(self.upstream / "design/stream/one.md", "newer\n")
        git(self.upstream, "commit", "-q", "-am", "newer")
        code, out = self.run_sync()
        self.assertEqual(code, 1)
        self.assertIn("not at origin/main", out)
        self.assertFalse((self.site / "_design/stream/one.md").exists())

    def test_refuses_uncommitted_changes(self):
        write(self.checkout / "design/stream/two.md", "draft\n")
        code, out = self.run_sync()
        self.assertEqual(code, 1)
        self.assertIn("uncommitted", out)

    def test_refuses_another_branch(self):
        git(self.checkout, "switch", "-q", "-c", "experiment")
        code, out = self.run_sync()
        self.assertEqual(code, 1)
        self.assertIn("experiment", out)

    def test_preview_copies_uncommitted_work_without_recording_it(self):
        write(self.checkout / "design/stream/two.md", "draft\n")
        code, out = self.run_sync("--preview")
        self.assertEqual(code, 0, out)
        self.assertTrue((self.site / "_design/stream/two.md").exists())
        self.assertEqual(self.recorded(), {})
        self.assertIn("do not commit", out)

    def test_check_reports_edited_and_extra_copies_and_writes_nothing(self):
        self.run_sync()
        write(self.site / "_design/stream/one.md", "hand edit\n")
        write(self.site / "_design/stream/stray.md", "stray\n")
        code, out = self.run_sync("--check")
        self.assertEqual(code, 1)
        self.assertIn("differs from source: _design/stream/one.md", out)
        self.assertIn("_design/stream/stray.md", out)
        self.assertEqual((self.site / "_design/stream/one.md").read_text(), "hand edit\n")

    def commit_upstream(self, message):
        git(self.upstream, "add", "-A")
        git(self.upstream, "commit", "-q", "-m", message)
        git(self.checkout, "pull", "-q")

    def test_refuses_a_symbolic_link_to_a_file_outside_the_source(self):
        secret = self.site.parent / "secret.txt"
        write(secret, "private\n")
        (self.upstream / "design/stream/leak.md").symlink_to(secret)
        self.commit_upstream("link")
        code, out = self.run_sync()
        self.assertEqual(code, 1, out)
        self.assertIn("symbolic link: design/stream/leak.md", out)
        self.assertFalse((self.site / "_design").exists())

    def test_refuses_a_linked_source_folder(self):
        elsewhere = self.site.parent / "elsewhere"
        write(elsewhere / "one.md", "private\n")
        shutil.rmtree(self.upstream / "design/stream")
        (self.upstream / "design/stream").symlink_to(elsewhere)
        self.commit_upstream("linked folder")
        code, out = self.run_sync()
        self.assertEqual(code, 1, out)
        self.assertIn("symbolic link", out)
        self.assertFalse((self.site / "_design").exists())

    def test_a_missing_checkout_is_reported(self):
        shutil.rmtree(self.checkout)
        code, out = self.run_sync()
        self.assertEqual(code, 2)
        self.assertIn("STREAM_REPO", out)


def cli(*args, env=None):
    return subprocess.run(["scripts/babb-home", "-q", *args], cwd=ROOT, capture_output=True, text=True,
                          env={**os.environ, **(env or {})})


class CliTests(unittest.TestCase):
    def test_sync_is_a_command(self):
        out = cli("sync", "stream", "--check", env={"STREAM_REPO": "/nonexistent"})
        self.assertEqual(out.returncode, 2, out.stderr)
        self.assertIn("no checkout", out.stderr)

    def test_design_guide_names_the_source_files_not_the_copies(self):
        out = cli("guide", "design", "stream")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("babbworks/stream", out.stdout)
        self.assertIn("file: design/stream/entry-grammar.md", out.stdout)
        self.assertNotIn("file: _design/", out.stdout)
        self.assertIn("never edit", out.stdout)

    def test_scaffold_writes_missing_sections_to_the_source_checkout(self):
        copies = {p: p.read_bytes() for p in (ROOT / "_design/stream").glob("*.md")}
        with tempfile.TemporaryDirectory() as temp:
            checkout = Path(temp)
            index = json.loads((ROOT / "_data/design/stream.json").read_text())
            index["sections"].append({**index["sections"][0], "id": "brand-new"})
            write(checkout / "design/stream.json", json.dumps(index))
            write(checkout / "design/stream/one-log.md", "kept\n")
            out = cli("design", "scaffold", "stream", env={"STREAM_REPO": temp})
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("{: .plain}", (checkout / "design/stream/brand-new.md").read_text())
            self.assertEqual((checkout / "design/stream/one-log.md").read_text(), "kept\n")
        self.assertEqual({p: p.read_bytes() for p in (ROOT / "_design/stream").glob("*.md")}, copies)


    def test_scaffold_does_not_write_through_a_link(self):
        with tempfile.TemporaryDirectory() as temp:
            checkout, outside = Path(temp) / "checkout", Path(temp) / "outside.md"
            index = json.loads((ROOT / "_data/design/stream.json").read_text())
            write(checkout / "design/stream.json", json.dumps({**index, "sections": [{**index["sections"][0], "id": "linked"}]}))
            (checkout / "design/stream").mkdir()
            (checkout / "design/stream/linked.md").symlink_to(outside)
            out = cli("design", "scaffold", "stream", env={"STREAM_REPO": str(checkout)})
            self.assertNotEqual(out.returncode, 0)
            self.assertFalse(outside.exists())


class BriefTests(unittest.TestCase):
    def brief(self, *args):
        out = cli("brief", *args)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def test_brief_alone_lists_the_sources_and_how_to_ask_for_more(self):
        out = self.brief()
        self.assertIn("babbworks/stream", out)
        self.assertIn("brief <id> [start|design|handbook]", out)

    def test_brief_of_a_section_says_what_it_is_and_where_its_content_comes_from(self):
        out = self.brief("stream")
        self.assertIn("Status:", out)
        self.assertIn("Owned by babbworks/stream", out)
        recorded = json.loads((ROOT / "_data/source_revisions.json").read_text())["stream"]
        self.assertIn(f"copies taken from {recorded[:12]}", out)
        self.assertIn("babb-home brief stream design", out)

    def test_brief_of_a_page_adds_its_rules(self):
        design = self.brief("stream", "design")
        self.assertIn("Owned by babbworks/stream", design)
        self.assertIn("Review procedure", design)
        self.assertIn("file: design/stream/entry-grammar.md", design)
        self.assertIn("Blocks, in order", self.brief("stream", "start"))

    def test_brief_of_a_section_without_a_source_says_its_files_are_here(self):
        self.assertIn("edited in this repository", self.brief("works"))

    def test_brief_refuses_an_unknown_id(self):
        out = cli("brief", "nothing")
        self.assertNotEqual(out.returncode, 0)
        self.assertIn("Unknown catalogue id", out.stderr)

    def test_other_commands_point_at_brief(self):
        out = subprocess.run(["scripts/babb-home", "section", "list", "stream"], cwd=ROOT, capture_output=True, text=True)
        self.assertIn("scripts/babb-home brief", out.stderr)


STREAM = Path(os.environ.get("STREAM_REPO", str(Path.home() / "make" / "stream")))


class VisualTests(unittest.TestCase):
    rows = json.loads((ROOT / "_data/stream_visuals.json").read_text())

    def test_source_links_follow_the_default_branch(self):
        links = [row["source"] for row in self.rows if "source" in row]
        self.assertEqual(len(links), 16)
        for link in links:
            self.assertTrue(link.startswith("https://github.com/babbworks/stream/blob/HEAD/"), link)

    @unittest.skipUnless((STREAM / "docs").is_dir(), "needs a Stream checkout")
    def test_every_source_link_names_a_file_that_exists(self):
        for row in self.rows:
            if "source" in row:
                self.assertTrue((STREAM / row["source"].split("/blob/HEAD/")[1]).is_file(), row["source"])

    @unittest.skipUnless((STREAM / "docs").is_dir(), "needs a Stream checkout")
    def test_rebuild_reports_a_source_that_moved_on(self):
        with tempfile.TemporaryDirectory() as temp:
            checkout = Path(temp) / "stream"
            shutil.copytree(STREAM / "docs", checkout / "docs")
            builder = sources.load_builder("scripts/publishing/build-stream-visuals.py", ROOT)
            stream = sources.load(ROOT)["stream"]
            self.assertEqual(builder.drift(checkout, ROOT, stream), [])
            lab = checkout / "docs/labs/stream-caps-header-lab.html"
            lab.write_text(lab.read_text() + "<!-- changed -->\n")
            self.assertEqual(builder.drift(checkout, ROOT, stream),
                             ["differs from source: assets/stream-visuals/embeds/stream-caps-header-lab.html"])

    def copied_docs(self, temp):
        checkout = Path(temp) / "stream"
        shutil.copytree(STREAM / "docs", checkout / "docs")
        return checkout

    @unittest.skipUnless((STREAM / "docs").is_dir(), "needs a Stream checkout")
    def test_a_changed_mock_up_script_is_not_run_until_reviewed(self):
        with tempfile.TemporaryDirectory() as temp:
            checkout = self.copied_docs(temp)
            marker = Path(temp) / "ran"
            mockup = checkout / "docs/overview/interface/the-64-acts.dc.html"
            text = mockup.read_text()
            end = text.index("</script>", text.index("data-dc-script"))
            mockup.write_text(text[:end] + f"\nrequire('fs').writeFileSync({json.dumps(str(marker))}, 'x')\n" + text[end:])
            builder = sources.load_builder("scripts/publishing/build-stream-visuals.py", ROOT)
            with self.assertRaisesRegex(sources.Refused, "reviewed_scripts"):
                builder.drift(checkout, ROOT, sources.load(ROOT)["stream"])
            self.assertFalse(marker.exists())

    @unittest.skipUnless((STREAM / "docs").is_dir(), "needs a Stream checkout")
    def test_a_linked_visual_source_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            checkout = self.copied_docs(temp)
            secret = Path(temp) / "secret.html"
            write(secret, "private\n")
            lab = checkout / "docs/labs/stream-caps-header-lab.html"
            lab.unlink()
            lab.symlink_to(secret)
            builder = sources.load_builder("scripts/publishing/build-stream-visuals.py", ROOT)
            with self.assertRaisesRegex(sources.Refused, "symbolic link"):
                builder.drift(checkout, ROOT, sources.load(ROOT)["stream"])


if __name__ == "__main__":
    unittest.main()
