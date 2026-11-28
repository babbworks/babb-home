#!/usr/bin/env python3
"""Manage explicitly evidenced, directional relationships between published notes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / '_data' / 'telegraph'
TYPES = ('derived-from', 'responds-to', 'supersedes', 'tests', 'documents', 'continues')


def load():
    path = DATA / 'relations.json'
    return json.loads(path.read_text()) if path.exists() else []


def validate(relations, posts):
    known = {p['id'] for p in posts if p.get('status') == 'live'}
    sections = {p['id']: p.get('section') for p in posts if p.get('status') == 'live'}
    ids, edges = set(), set()
    for relation in relations:
        source, target, kind = (relation.get(k) for k in ('from', 'to', 'type'))
        evidence = relation.get('evidence', {})
        edge = (source, kind, target)
        expected = 'rel-' + hashlib.sha256('\0'.join(edge).encode()).hexdigest()[:12] if all(edge) else None
        if source not in known or target not in known or source == target or kind not in TYPES:
            raise ValueError('Invalid relation endpoints or type: ' + str(edge))
        if sections[source] != sections[target]: raise ValueError('Cross-section relations are not yet supported by the reader')
        url = urlparse(evidence.get('url', ''))
        if url.scheme != 'https' or not url.hostname or not evidence.get('note', '').strip():
            raise ValueError('Every relation needs an HTTPS evidence URL and a specific explanation')
        if relation.get('id') != expected or expected in ids or edge in edges:
            raise ValueError('Invalid or duplicate relation: ' + str(edge))
        ids.add(expected); edges.add(edge)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    show = sub.add_parser('list'); show.add_argument('--post')
    sub.add_parser('validate')
    add = sub.add_parser('add'); add.add_argument('source'); add.add_argument('type', choices=TYPES); add.add_argument('target'); add.add_argument('--evidence-url', required=True); add.add_argument('--evidence-note', required=True)
    remove = sub.add_parser('remove'); remove.add_argument('id')
    args = parser.parse_args(); rows = load(); posts = json.loads((DATA / 'posts.json').read_text())
    validate(rows, posts)
    if args.command == 'list':
        print(json.dumps([r for r in rows if not args.post or args.post in (r['from'], r['to'])], ensure_ascii=False, indent=2)); return
    if args.command == 'validate': print(f'{len(rows)} relationships valid'); return
    if args.command == 'add':
        key = (args.source, args.type, args.target)
        rows.append({'id':'rel-' + hashlib.sha256('\0'.join(key).encode()).hexdigest()[:12], 'from':args.source, 'type':args.type, 'to':args.target, 'evidence':{'url':args.evidence_url, 'note':args.evidence_note}})
    else:
        if not any(r['id'] == args.id for r in rows): raise SystemExit('No matching relationship')
        rows = [r for r in rows if r['id'] != args.id]
    validate(rows, posts)
    path = DATA / 'relations.json'; tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n'); os.replace(tmp, path)
    print('Saved', len(rows), 'relationships')


if __name__ == '__main__': main()
