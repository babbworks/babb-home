"""Validate and inspect structured, source-linked Handbook content."""
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
KINDS = {'paragraph', 'notice', 'code', 'list', 'links'}


def load(catalog_id, root=ROOT):
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', catalog_id):
        raise ValueError('Invalid catalogue id')
    path = Path(root) / '_data' / 'handbook' / (catalog_id + '.json')
    if not path.is_file(): raise ValueError('No Handbook content: ' + str(path))
    return path, json.loads(path.read_text(encoding='utf-8'))


def validate(data):
    errors = []
    for key in ('title', 'intro', 'status', 'source_repo', 'source_revision'):
        if not isinstance(data.get(key), str) or not data[key].strip(): errors.append(f'{key}: required text')
    repo_text = data.get('source_repo', '')
    repo = urlparse(repo_text if isinstance(repo_text, str) else '')
    if repo.scheme != 'https' or not repo.hostname: errors.append('source_repo: absolute HTTPS URL required')
    sources = data.get('source_files')
    if not isinstance(sources, list) or not sources or any(not isinstance(p, str) or not p or p.startswith('/') or '..' in p.split('/') for p in sources):
        errors.append('source_files: nonempty repository-relative paths required')
        sources = []
    sections = data.get('sections')
    if not isinstance(sections, list) or not sections: return errors + ['sections: nonempty list required']
    ids = set()
    for n, section in enumerate(sections, 1):
        if not isinstance(section, dict): errors.append(f'section {n}: object required'); continue
        identifier = section.get('id', '')
        if not isinstance(identifier, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', identifier) or identifier in ids: errors.append(f'section {n}: unique kebab-case id required')
        if isinstance(identifier, str): ids.add(identifier)
        for key in ('title', 'label', 'lead'):
            if not isinstance(section.get(key), str) or not section[key].strip(): errors.append(f'{identifier}: {key} required')
        refs = section.get('sources')
        if not isinstance(refs, list) or not refs: errors.append(f'{identifier}: at least one source required')
        else:
            for ref in refs:
                if not isinstance(ref, dict) or not ref.get('label') or ref.get('path') not in sources: errors.append(f'{identifier}: source must name a declared source file')
        blocks = section.get('blocks')
        if not isinstance(blocks, list) or not blocks: errors.append(f'{identifier}: blocks required'); continue
        for block in blocks:
            if not isinstance(block, dict) or block.get('type') not in KINDS: errors.append(f'{identifier}: invalid block'); continue
            kind = block['type']
            if kind in ('paragraph', 'notice', 'code') and (not isinstance(block.get('text'), str) or not block['text'].strip()): errors.append(f'{identifier}: {kind} needs text')
            if kind == 'code' and not block.get('language'): errors.append(f'{identifier}: code needs language')
            if kind in ('list', 'links'):
                items = block.get('items')
                if not isinstance(items, list) or not items: errors.append(f'{identifier}: {kind} needs items'); continue
                for item in items:
                    if kind == 'list' and (not isinstance(item, str) or not item.strip()): errors.append(f'{identifier}: invalid list item')
                    if kind == 'links':
                        if not isinstance(item, dict) or not item.get('label') or not isinstance(item.get('url'), str): errors.append(f'{identifier}: invalid link'); continue
                        url = item['url']; parsed = urlparse(url)
                        if not (url.startswith('/') and not url.startswith('//')) and not (parsed.scheme == 'https' and parsed.hostname): errors.append(f'{identifier}: links must be local paths or HTTPS URLs')
    routes = data.get('routes')
    if not isinstance(routes, list) or not routes: errors.append('routes: nonempty list required')
    else:
        for route in routes:
            if not isinstance(route, dict) or not isinstance(route.get('id'), str) or route['id'] not in ids or any(not route.get(k) for k in ('title', 'eyebrow', 'description')): errors.append('route: title, description, eyebrow and an existing section id required')
    return errors


def source_changes(data, checkout):
    """Compare the recorded revision to local HEAD, including uncommitted source edits."""
    checkout = Path(checkout)
    paths = data['source_files']
    for command in (['diff', '--name-only', data['source_revision'], 'HEAD', '--', *paths], ['status', '--porcelain', '--untracked-files=all', '--', *paths]):
        result = subprocess.run(['git', '-C', str(checkout), *command], text=True, capture_output=True)
        if result.returncode: raise ValueError(result.stderr.strip() or 'Cannot compare source revision')
        if result.stdout.strip(): return result.stdout.strip()
    return ''
