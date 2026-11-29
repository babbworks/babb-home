#!/usr/bin/env python3
"""Sync the publishing taxonomy into Jekyll's data directory.

Source of truth: docs/publishing/taxonomy.yml (human-readable).
Generated copy: _data/telegraph/taxonomy.json (machine-readable, committed).

The Notes page reads the generated JSON through Liquid
(site.data.telegraph.taxonomy) and embeds it for stream-notes.js, so no
category or series list is hardcoded in either. Run this after any change
to taxonomy.yml:

    python3 scripts/publishing/sync-taxonomy.py

Requires PyYAML. The generated file is committed because the deploy
workflow runs a plain `jekyll build` with no pre-build step.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs" / "publishing" / "taxonomy.yml"
TARGET = ROOT / "_data" / "telegraph" / "taxonomy.json"

try:
    import yaml
except ImportError:
    raise SystemExit("PyYAML is required: pip install pyyaml")


def fail(message):
    raise SystemExit(f"taxonomy sync: {message}")


def main():
    taxonomy = yaml.safe_load(SOURCE.read_text())
    if not isinstance(taxonomy, dict):
        fail(f"{SOURCE} did not parse as a mapping")

    categories = taxonomy.get("categories") or []
    category_ids = [c.get("id") for c in categories]
    if len(category_ids) != len(set(category_ids)) or not all(category_ids):
        fail("categories must have unique, non-empty ids")
    for category in categories:
        if not category.get("name"):
            fail(f"category {category.get('id')!r} has no name")

    series = taxonomy.get("series") or []
    series_ids = [s.get("id") for s in series]
    if len(series_ids) != len(set(series_ids)) or not all(series_ids):
        fail("series must have unique, non-empty ids")
    section_ids = set((taxonomy.get("sections") or {}).keys())
    for item in series:
        if item.get("category") not in category_ids:
            fail(f"series {item.get('id')!r} has unknown category {item.get('category')!r}")
        if not item.get("name"):
            fail(f"series {item.get('id')!r} has no name")
        for section in item.get("sections") or []:
            if section not in section_ids:
                fail(f"series {item.get('id')!r} lists unknown section {section!r}")

    for section, record in (taxonomy.get("sections") or {}).items():
        for category in record.get("categories") or []:
            if category not in category_ids:
                fail(f"section {section!r} lists unknown category {category!r}")

    tags = taxonomy.get("tags") or []
    tag_ids = [t.get("id") for t in tags]
    if len(tag_ids) != len(set(tag_ids)) or not all(tag_ids):
        fail("tags must have unique, non-empty ids")

    output = dict(taxonomy)
    output["_meta"] = {
        "generated_by": "scripts/publishing/sync-taxonomy.py",
        "generated_from": "docs/publishing/taxonomy.yml",
        "note": "Generated file — do not edit by hand. Edit docs/publishing/taxonomy.yml and re-run the sync script.",
    }
    TARGET.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
    print(
        f"wrote {TARGET.relative_to(ROOT)}: "
        f"{len(categories)} categories, {len(series)} series, "
        f"{len(tags)} tags, {len(section_ids)} sections"
    )


if __name__ == "__main__":
    sys.exit(main())
