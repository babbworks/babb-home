"""Version-scoped stale-term lint for spec updates.

A hit is allowed only when the same line carries an explicit disposition
marker (retain-historical / superseded / data-disposition=...) or a recorded
owner waiver names file:line or the term. Silence never waives.
"""
import re
from pathlib import Path

DEFAULT_TERMS = [
    {"id": "64-verbs", "pattern": r"\b64 verb", "disposition": "rewrite"},
    {"id": "64-acts", "pattern": r"\b64 acts\b", "disposition": "rewrite"},
    {"id": "eight-blocks", "pattern": r"eight blocks of eight", "disposition": "rewrite"},
    {"id": "profile-prefix", "pattern": r"\[P:\]|\b(?-i:[A-Z]:[A-Z]{2,}\b)|optional profile", "disposition": "rewrite"},
    {"id": "wildcard-example", "pattern": r":[\*]\b|agent:[\*]", "disposition": "rewrite"},
    {"id": "rec-ps", "pattern": r"<code>(rec|ps)</code>|\"rec\":", "disposition": "retain-historical"},
    {"id": "implied-use", "pattern": r"implied <code>use</code>|implied use(?!d)", "disposition": "rewrite"},
    {"id": "v01", "pattern": r"\bv0\.1[a-z]?\b", "disposition": "retain-historical"},
    {"id": "version-1-kernel", "pattern": r"\bversion 1 kernel\b", "disposition": "retain-historical"},
]
ALLOW_MARKERS = ("retain-historical", "superseded", "data-disposition=", "historical:")


def scan_text(text, path, terms=None, waivers=None):
    waivers = waivers or {}
    hits = []
    for number, line in enumerate(text.splitlines(), 1):
        if any(marker in line for marker in ALLOW_MARKERS):
            continue
        for term in terms or DEFAULT_TERMS:
            if re.search(term["pattern"], line, re.I):
                key = f"{path}:{number}"
                if key in waivers or term["id"] in waivers:
                    continue
                hits.append({"path": str(path), "line": number, "term": term["id"],
                             "disposition": term["disposition"], "text": line.strip()[:200]})
    return hits


def scan_paths(root, relative_paths, terms=None, waivers=None):
    root = Path(root)
    hits = []
    for relative in relative_paths:
        path = root / relative
        if path.is_file():
            hits += scan_text(path.read_text(encoding="utf-8", errors="ignore"), relative, terms, waivers)
    return hits
