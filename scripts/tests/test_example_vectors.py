import hashlib, json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "publishing"))
import example_vectors, stale_terms  # noqa: E402

def fixture(root, registry=True, start=None):
    (root/"standards/stream").mkdir(parents=True); (root/"_data").mkdir()
    (root/"standards/stream/index.html").write_text(start or
      '<!-- BLOCK: hero -->\n<figure class="specimen"><span>c12 GRANT x</span></figure>\n'
      '<!-- BLOCK: overview -->\n<!-- retain-historical -->\nold\n')
    if registry:
        canon='{"c":12}'
        reg={"current":"gen-spec-2",
          "start_blocks":[{"id":"hero","reviewed_against":"gen-spec-2","disposition":"current"},
                          {"id":"overview","reviewed_against":"gen-spec-2","disposition":"historical-labelled"}],
          "examples":[{"id":"hero","reviewed_against":"gen-spec-2","disposition":"current",
            "display":["c12 GRANT x"],
            "vectors":[{"id":"grant","canonical_bytes":canon,
              "digest":hashlib.sha256(canon.encode()).hexdigest(),
              "verdict":{"accepted":True}}]}],
          "assets":[]}
        (root/"_data/example_vectors.json").write_text(json.dumps(reg))
        return reg

class ExampleVectorsTest(unittest.TestCase):
    def run_gate(self, **kw):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); fixture(root, **kw)
            return example_vectors.build_example_report(root, "stream", "gen-spec-2")
    def test_pass(self):
        self.assertEqual(self.run_gate()[1], [])
    def test_missing_registry_fails(self):
        self.assertTrue(any("registry missing" in e for e in self.run_gate(registry=False)[1]))
    def test_unregistered_block_and_stale_patterns(self):
        errors=self.run_gate(start='<!-- BLOCK: hero -->\n<!-- BLOCK: extra -->\n64 verb names [P:]VERB R:ACT agent:*')[1]
        self.assertTrue(any("extra" in e for e in errors))
        hits={h["term"] for h in stale_terms.scan_text("64 verb names, eight blocks of eight, R:ACT, agent:*", "x")}
        self.assertTrue({"64-verbs","eight-blocks","profile-prefix","wildcard-example"} <= hits)
    def test_bad_digest_and_ocr_stale_asset_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); reg=fixture(root)
            reg["examples"][0]["vectors"][0]["digest"]="0"*64
            reg["assets"]=[{"path":"assets/x.png","sha256":"a"*64,"ocr_transcript":"64 verb names",
                            "reviewed_against":"gen-spec-2","disposition":"current"}]
            (root/"_data/example_vectors.json").write_text(json.dumps(reg))
            errors=example_vectors.build_example_report(root,"stream","gen-spec-2")[1]
            self.assertTrue(any("digest !=" in e for e in errors))
            self.assertTrue(any("OCR stale" in e for e in errors))
    def test_real_registry_vectors_digest(self):
        reg=json.loads((Path(__file__).resolve().parents[2]/"_data/example_vectors.json").read_text())
        for ex in reg["examples"]:
            for v in ex.get("context_vectors",[])+ex["vectors"]:
                self.assertEqual(hashlib.sha256(v["canonical_bytes"].encode()).hexdigest(), v["digest"])
                self.assertTrue(v["verdict"]["accepted"])
if __name__=="__main__": unittest.main()
