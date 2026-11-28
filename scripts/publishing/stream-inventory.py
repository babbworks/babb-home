#!/usr/bin/env python3
"""Inventory Stream source files against the local Telegraph publication register."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stream', type=Path, help='Stream checkout')
    parser.add_argument('--write', type=Path, help='Write JSON inventory instead of printing it')
    args = parser.parse_args()
    stream = args.stream.resolve()
    revision = subprocess.check_output(['git', '-C', str(stream), 'rev-parse', 'HEAD'], text=True).strip()
    tracked = set(subprocess.check_output(['git', '-C', str(stream), 'ls-files', '-z'], text=True).split('\0'))
    untracked = set(subprocess.check_output(['git', '-C', str(stream), 'ls-files', '--others', '--exclude-standard', '-z'], text=True).split('\0'))
    register = json.loads((ROOT / '_data/telegraph/posts.json').read_text())
    dispositions_file = ROOT / '_data/telegraph/stream-dispositions.json'
    dispositions = json.loads(dispositions_file.read_text()) if dispositions_file.exists() else {}
    rows = []
    for group in ('docs', 'spec', 'labs'):
        directory = stream / group
        if not directory.exists():
            continue
        for path in sorted(p for p in directory.rglob('*') if p.is_file() and not any(x.startswith('.') for x in p.relative_to(stream).parts)):
            name = path.relative_to(stream).as_posix()
            if name not in tracked and name not in untracked:
                continue
            matches = [r for r in register if r.get('status') == 'live' and (r.get('source_path') == name or any(s.get('repository') == 'babbworks/stream' and s.get('path') == name for s in r.get('sources', [])))]
            # Existing Creation posts predate source_path metadata; identify their exact numbered sources only.
            if not matches and name.startswith('docs/creation/analysis/') and path.name[:2].isdigit():
                matches = [r for r in register if r.get('series') == 'creation' and r.get('series_order') == int(path.name[:2]) and r.get('status') == 'live']
            deferred = name.startswith(('labs/', 'docs/labs/'))
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            def recorded_hash(row):
                source = next((s for s in row.get('sources', []) if s.get('repository') == 'babbworks/stream' and s.get('path') == name), None)
                return source.get('sha256') if source else (row.get('source_sha256') if row.get('source_path') == name else None)
            changed = matches and all(recorded_hash(r) and recorded_hash(r) != digest for r in matches)
            status = 'published-source-changed' if changed else ('adapted' if matches and all(r.get('publication_kind') == 'adaptation' for r in matches) else 'published')
            rows.append({'path': name, 'sha256': digest, 'tracked': name in tracked,
                         'status': status if matches else ('deferred-labs' if deferred else ('classified-not-published' if name in dispositions else 'unreviewed')),
                         'posts': [{'id': r['id'], 'url': r['telegraph_url']} for r in matches],
                         'disposition': dispositions.get(name)})
    result = {'repository': 'babbworks/stream', 'checkout_revision': revision, 'files': rows}
    output = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.write:
        args.write.parent.mkdir(parents=True, exist_ok=True)
        args.write.write_text(output)
    else:
        print(output, end='')


if __name__ == '__main__':
    main()
