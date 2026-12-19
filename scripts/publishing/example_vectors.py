"""Example-vector + asset-OCR + per-block Start gate for spec updates.

Why: the gen-spec-2 spec-update passed while the Start hero showed a
pre-gen-spec-2 README specimen (wildcard grant, R:ACT, undeclared data)
and "64 verb names". Text lint cannot judge shown entries, and text
inside images is invisible to it. This gate requires:
- every Start BLOCK registered with reviewed_against + disposition
  (current | historical-labelled; historical needs a visible marker
  comment in the block);
- every specimen figure registered in _data/example_vectors.json with
  display lines present verbatim in the page and kernel-judged vectors
  whose digest is sha256(canonical_bytes) and verdict accepted
  (or disposition historical-labelled);
- every Start <img> registered as an asset with sha256 + OCR
  transcript + reviewed_against; stale lint runs over OCR text.
Silence never waives; waivers are explicit example:<id>/block:<id>/
asset:<path> rows.
"""
import hashlib
import json
import re
from pathlib import Path

import stale_terms

DISPOSITIONS = {"current", "historical-labelled"}


def _norm(text):
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()
    return re.sub(r"\s+([()])", r"\1", text)


def build_example_report(root, catalog_id, current, waivers=None):
    root, waivers = Path(root), waivers or {}
    start_rel = f"standards/{catalog_id}/index.html"
    start_path = root / start_rel
    start = start_path.read_text(encoding="utf-8", errors="ignore") if start_path.exists() else ""
    reg_path = root / "_data" / "example_vectors.json"
    blocks = re.findall(r"<!-- BLOCK: ([\w-]+) -->", start)
    specimens = re.findall(r'class="specimen"', start)
    imgs = re.findall(r'<img[^>]+src="([^"]+)"', start)
    if not reg_path.exists():
        if specimens or blocks:
            return {"blocks": blocks, "examples": [], "assets": []}, [
                "example_vectors registry missing but Start has blocks/specimens"]
        return {"blocks": [], "examples": [], "assets": []}, []
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    errors = []
    if reg.get("current") != current:
        errors.append(f"example_vectors current {reg.get('current')!r} != {current!r}")
    # per-block Start reviewed_against
    registered = {b.get("id"): b for b in reg.get("start_blocks", [])}
    block_text = {}
    parts = re.split(r"<!-- BLOCK: ([\w-]+) -->", start)
    for i in range(1, len(parts) - 1, 2):
        block_text[parts[i]] = parts[i + 1]
    for block in blocks:
        row = registered.get(block)
        if f"block:{block}" in waivers:
            continue
        if not row:
            errors.append(f"Start block {block} not registered in example_vectors")
            continue
        if row.get("reviewed_against") != current:
            errors.append(f"Start block {block} not reviewed_against {current}")
        if row.get("disposition") not in DISPOSITIONS:
            errors.append(f"Start block {block} disposition {row.get('disposition')!r}")
        if row.get("disposition") == "historical-labelled" and \
                "retain-historical" not in block_text.get(block, ""):
            errors.append(f"Start block {block} historical-labelled without retain-historical marker")
    for block in registered:
        if block not in blocks:
            errors.append(f"example_vectors block {block} not on Start page (stale registry)")
    # specimens / examples
    examples = reg.get("examples", [])
    if specimens and not examples:
        errors.append("Start specimen present but no registered examples")
    page_norm = _norm(start)
    for ex in examples:
        eid = ex.get("id")
        if f"example:{eid}" in waivers:
            continue
        if ex.get("reviewed_against") != current:
            errors.append(f"example {eid} not reviewed_against {current}")
        if ex.get("disposition") not in DISPOSITIONS:
            errors.append(f"example {eid} disposition {ex.get('disposition')!r}")
        src = root / ex.get("source", start_rel)
        src_norm = _norm(src.read_text(encoding="utf-8", errors="ignore")) if src.exists() else page_norm
        for line in ex.get("display", []):
            if _norm(line) not in src_norm:
                errors.append(f"example {eid} display line not on page: {line[:80]}")
        if ex.get("disposition") == "current":
            vectors = ex.get("vectors", [])
            if not vectors:
                errors.append(f"example {eid} current but no kernel-judged vectors")
            for v in list(ex.get("context_vectors", [])) + vectors:
                digest = hashlib.sha256(v.get("canonical_bytes", "").encode()).hexdigest()
                if digest != v.get("digest"):
                    errors.append(f"example {eid} vector {v.get('id')} digest != sha256(canonical_bytes)")
                if not (v.get("verdict") or {}).get("accepted"):
                    errors.append(f"example {eid} vector {v.get('id')} verdict not accepted")
    # assets / OCR
    assets = reg.get("assets", [])
    by_path = {a.get("path"): a for a in assets}
    for src in imgs:
        if src not in by_path and f"asset:{src}" not in waivers:
            errors.append(f"Start img {src} not registered asset (sha256/OCR/reviewed_against)")
    for asset in assets:
        path = asset.get("path")
        if f"asset:{path}" in waivers:
            continue
        if asset.get("reviewed_against") != current:
            errors.append(f"asset {path} not reviewed_against {current}")
        if asset.get("disposition") not in DISPOSITIONS:
            errors.append(f"asset {path} disposition {asset.get('disposition')!r}")
        if not asset.get("ocr_transcript"):
            errors.append(f"asset {path} missing ocr_transcript")
        else:
            for hit in stale_terms.scan_text(asset["ocr_transcript"], f"asset:{path}", waivers=waivers):
                if asset.get("disposition") != "historical-labelled":
                    errors.append(f"asset {path} OCR stale term {hit['term']}")
        local = root / str(path).lstrip("/")
        if local.is_file():
            digest = hashlib.sha256(local.read_bytes()).hexdigest()
            if digest != asset.get("sha256"):
                errors.append(f"asset {path} sha256 mismatch")
        elif not re.fullmatch(r"[0-9a-f]{64}", asset.get("sha256") or ""):
            errors.append(f"asset {path} sha256 not 64-hex")
    return {"blocks": blocks, "examples": [e.get("id") for e in examples],
            "assets": [a.get("path") for a in assets]}, errors
