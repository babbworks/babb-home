import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "publishing"))
import spec_update  # noqa: E402
import stale_terms  # noqa: E402


def fixture(root, reviewed_against="vY", disposition="answered", prose="128 positions."):
    (root / "_data" / "design").mkdir(parents=True)
    (root / "_design" / "stream").mkdir(parents=True)
    (root / "standards" / "stream").mkdir(parents=True)
    (root / "_data" / "handbook").mkdir(parents=True)
    index = {"repo": "x/stream", "current": "vY",
             "versions": [{"id": "vY", "label": "vY", "documents": [{"path": "spec/versions/vY.md", "role": "critical"}]}],
             "sections": [{"id": "verbs", "title": "Verbs", "version": "vY", "state": None, "published": True,
                           "reviewed": "2026-12-19", "commit": "abc", "reviewed_against": reviewed_against,
                           "sources": ["spec/versions/vY.md"]}]}
    (root / "_data" / "design" / "stream.json").write_text(json.dumps(index))
    cite = ' data-citation="spec §1"' if disposition != "open" else ""
    (root / "_design" / "stream" / "verbs.md").write_text(
        f"{prose}\n\n### Open questions\n\n#### Do verbs cover domains?\n"
        f'{{: #do-verbs data-state="open" data-disposition="{disposition}"{cite}}}\n')
    (root / "standards" / "stream" / "index.html").write_text("gen-spec")
    (root / "_data" / "catalog.yml").write_text("status: current")
    (root / "_data" / "handbook" / "stream.json").write_text("{}")


class SpecUpdateTest(unittest.TestCase):
    def report(self, changed=("spec/versions/vY.md",), waivers=None, **kw):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture(root, **kw)
            return spec_update.build_report(root, "stream", "vX", "vY", list(changed), waivers)

    def test_pass_maps_section_and_question(self):
        report = self.report()
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["sections"][0]["affected_by"], ["spec/versions/vY.md"])
        self.assertEqual(report["question_count"], 1)
        self.assertIn("coverage matrix", spec_update.render_markdown(report))

    def test_unreviewed_section_fails_waiver_passes(self):
        self.assertTrue(any("reviewed_against" in e for e in self.report(reviewed_against="vX")["errors"]))
        waived = self.report(reviewed_against="vX", waivers={"verbs": "owner: historical"})
        self.assertEqual(waived["errors"], [])

    def test_stale_term_flags_unmarked_allows_historical(self):
        report = self.report(prose="The 64 verbs form blocks.")
        self.assertTrue(any("64-verbs" in e for e in report["errors"]))
        self.assertEqual(stale_terms.scan_text("64 verbs retain-historical", "x.md"), [])

    def test_unmapped_critical_and_missing_disposition_fail(self):
        self.assertTrue(any("unmapped critical" in e for e in self.report(changed=("spec/other.md",))["errors"]))
        report = self.report(disposition="bogus")
        self.assertTrue(any("lacks disposition" in e for e in report["errors"]))


if __name__ == "__main__":
    unittest.main()


class LabsMatrixTest(unittest.TestCase):
    def test_labs_rows_disposition_and_tier_a_readiness_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, up = Path(tmp) / "site", Path(tmp) / "up"
            fixture(root)
            (root / "_data" / "sources.json").write_text(json.dumps({"stream": {"labs": []}}))
            (root / "_data" / "lab_dispositions.json").write_text(json.dumps({"labs": {
                "2026-12-18-x": {"tier": "A", "disposition": "publish", "reviewed_against": "vY"}}}))
            lab = up / "labs" / "2026-12-18-x"; lab.mkdir(parents=True)
            (lab / "README.md").write_text("# X\n")
            (up / "labs" / "status.csv").write_text("date,lab,status,by,learned\n")
            report = spec_update.build_report(root, "stream", "vX", "vY", [], upstream=up)
            self.assertEqual(len(report["labs"]), 1)
            self.assertTrue(any("not formal" in e for e in report["errors"]))
            self.assertTrue(any("status MISSING" in e for e in report["errors"]))
            self.assertIn("## Labs", spec_update.render_markdown(report))
