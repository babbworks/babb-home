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


PHASE_NAMES = {1: "end", 2: "begin", 3: "instant"}


def _flatten_data(data, prefix=""):
    out = []
    for key in sorted(data):
        value, path = data[key], f"{prefix}{key}"
        if isinstance(value, dict):
            if set(value) == {"$open"}:
                continue
            out += _flatten_data(value, path + ".")
        elif isinstance(value, list):
            out.append(f"{path}={','.join(str(x) for x in value)}")
        elif value is not None:
            out.append(f"{path}={value}")
    return out


def _role_value(value):
    if isinstance(value, dict):
        if value.get("type") == "void":
            return "void"
        if value.get("type") == "digest":
            return "digest:" + value["value"][:19] + "\u2026"
        return json.dumps(value, sort_keys=True)
    return str(value)


def compact_line(vector):
    """Derived shorthand for one judged vector, recomputed from its
    canonical form. Display only; the canonical JSON line is the log form."""
    c = vector["canonical"]
    roles = " ".join(f"{k}={_role_value(c['roles'][k])}" for k in sorted(c["roles"]))
    data = " ".join(_flatten_data(c["data"]))
    cites = " cites=" + ",".join(x[:12] + "\u2026" for x in c["cites"]) if c["cites"] else ""
    return (f"c{c['c']}\u00b7{PHASE_NAMES.get(c['phase'], c['phase'])} kind={c['kind']} "
            f"actor={c['actor']} board={c['board']} grant={c['grant']}{cites} "
            f"roles{{{roles}}} data{{{data}}} #{vector['digest'][:12]}")

def _json_compact(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def c_line(vector, index):
    """Derived C struct-initializer representation of one judged vector.

    Illustrative type/field names only: not the current log encoding and
    not a kernel API. Recomputed exactly from the canonical form."""
    c = vector["canonical"]
    return (
        f"static const stream_act_t act_{index} = {{.c={c['c']},.phase={c['phase']},"
        f".kind={_json_compact(c['kind'])},.actor={_json_compact(c['actor'])},"
        f".board={_json_compact(c['board'])},.grant={_json_compact(c['grant'])},"
        f".cites_json={_json_compact(_json_compact(c['cites']))},"
        f".roles_json={_json_compact(_json_compact(c['roles']))},"
        f".data_json={_json_compact(_json_compact(c['data']))},"
        f".digest={_json_compact('sha256:' + vector['digest'])}}};"
    )


def _asm_str(value):
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def assembly_line(vector, index):
    """Derived generic assembler data-directive representation.

    Not the current log encoding and not assembled/executed code.
    Recomputed exactly from the canonical form."""
    c = vector["canonical"]
    fields = [c["kind"], c["actor"], c["board"], c["grant"],
              _json_compact(c["cites"]), _json_compact(c["roles"]),
              _json_compact(c["data"]), "sha256:" + vector["digest"]]
    return (f"act_{index}: .byte {c['c']},{c['phase']} # c,phase; "
            + "; ".join(f".asciz {_asm_str(x)}" for x in fields))


def build_example_report(root, catalog_id, current, waivers=None):
    root, waivers = Path(root), waivers or {}
    start_rel = f"standards/{catalog_id}/index.html"
    start_path = root / start_rel
    start = start_path.read_text(encoding="utf-8", errors="ignore") if start_path.exists() else ""
    reg_path = root / "_data" / "example_vectors.json"
    blocks = re.findall(r"<!-- BLOCK: ([\w-]+) -->", start)
    specimens = re.findall(r'class="specimen[ "]', start)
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
        src_raw = src.read_text(encoding="utf-8", errors="ignore") if src.exists() else start
        src_norm = _norm(src_raw)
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
        vectors = ex.get("vectors", [])
        for form in ex.get("display_forms", []):
            fid = form.get("id")
            lines = form.get("lines", [])
            for line in lines:
                if line not in src_raw and _norm(line) not in src_norm:
                    errors.append(f"example {eid} form {fid} line not on page: {line[:80]}")
            if fid == "canonical-json" and lines != [v.get("canonical_bytes") for v in vectors]:
                errors.append(f"example {eid} canonical-json form != vectors canonical_bytes")
            if fid == "compact" and lines != [compact_line(v) for v in vectors]:
                errors.append(f"example {eid} compact form != derived compact_line(vectors)")
            if fid == "c" and lines != [c_line(v, i + 1) for i, v in enumerate(vectors)]:
                errors.append(f"example {eid} c form != derived c_line(vectors)")
            if fid == "assembly" and lines != [assembly_line(v, i + 1) for i, v in enumerate(vectors)]:
                errors.append(f"example {eid} assembly form != derived assembly_line(vectors)")
            rep = [f"sha256:{hashlib.sha256(line.encode()).hexdigest()}" for line in lines]
            if form.get("representation_digests") != rep:
                errors.append(f"example {eid} form {fid} representation_digests != sha256(lines)")
            if form.get("digests") != [f"sha256:{v.get('digest')}" for v in vectors]:
                errors.append(f"example {eid} form {fid} digests != sha256: vector digests")
            for d in form.get("digests", []):
                if d not in src_raw:
                    errors.append(f"example {eid} form {fid} digest not on page: {d[:40]}")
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
