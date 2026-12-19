"""Expandable hero specimen: log-coded forms pinned to judged vectors."""
import hashlib, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "publishing"))
import example_vectors

class HeroSpecimenForms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (ROOT / "standards/stream/index.html").read_text()
        cls.css = (ROOT / "assets/css/babb-redesign.css").read_text()
        reg = json.loads((ROOT / "_data/example_vectors.json").read_text())
        cls.ex = [e for e in reg["examples"] if e["id"] == "stream-start-hero"][0]

    def test_tab_expandable_accessible(self):
        self.assertIn("data-specimen-expandable", self.page)
        self.assertIn('<details class="specimen-forms">', self.page)
        self.assertIn('class="specimen-tab" aria-label="Show these three acts as coded in the log"', self.page)
        self.assertNotIn('<details class="specimen-forms" open', self.page)  # verbose default
        self.assertIn(".specimen:has(.specimen-forms[open])", self.css)
        self.assertIn("grid-column: 1 / -1", self.css)
        self.assertIn("@media (max-width: 640px)", self.css)

    def test_forms_exact_and_on_page(self):
        forms = {f["id"]: f for f in self.ex["display_forms"]}
        self.assertEqual(set(forms), {"compact", "canonical-json", "c", "assembly"})
        vecs = self.ex["vectors"]
        self.assertEqual(forms["canonical-json"]["lines"], [v["canonical_bytes"] for v in vecs])
        self.assertEqual(forms["compact"]["lines"], [example_vectors.compact_line(v) for v in vecs])
        self.assertEqual(forms["c"]["lines"], [example_vectors.c_line(v, i + 1) for i, v in enumerate(vecs)])
        self.assertEqual(forms["assembly"]["lines"], [example_vectors.assembly_line(v, i + 1) for i, v in enumerate(vecs)])
        for f in forms.values():
            self.assertEqual(f["representation_digests"],
                [f"sha256:{hashlib.sha256(x.encode()).hexdigest()}" for x in f["lines"]])
        for vid in ("json", "compact", "c", "assembly"):
            self.assertIn(f'id="specimen-view-{vid}"', self.page)
            self.assertIn(f'data-view="{vid}"', self.page)
        self.assertIn("Only the JSON view is the current log encoding", self.page)
        self.assertIn("not the current log encoding and not a kernel API", self.page)
        self.assertIn("not the current log encoding and is not assembled", self.page)
        for f in forms.values():
            self.assertEqual(f["digests"], [f"sha256:{v['digest']}" for v in vecs])
            for line in f["lines"] + f["digests"]:
                self.assertIn(line, self.page)
        for v in vecs:
            self.assertEqual(hashlib.sha256(v["canonical_bytes"].encode()).hexdigest(), v["digest"])
            self.assertTrue(v["verdict"]["accepted"])

    def test_gate_passes_forms(self):
        report, errors = example_vectors.build_example_report(ROOT, "stream", "gen-spec-2")
        self.assertEqual([e for e in errors if "form" in e or "digest" in e], [])

if __name__ == "__main__":
    unittest.main()
