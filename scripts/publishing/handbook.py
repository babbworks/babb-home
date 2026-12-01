"""Validate and inspect structured, source-linked Handbook content."""
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlparse
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / '_data' / 'handbook_schema.json'


def schema(root=ROOT):
    return json.loads((Path(root) / '_data' / 'handbook_schema.json').read_text(encoding='utf-8'))


def load(catalog_id, root=ROOT):
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', catalog_id):
        raise ValueError('Invalid catalogue id')
    path = Path(root) / '_data' / 'handbook' / (catalog_id + '.json')
    if not path.is_file(): raise ValueError('No Handbook content: ' + str(path))
    return path, json.loads(path.read_text(encoding='utf-8'))


def validate(data, contract=None):
    contract = contract or schema()
    errors = []
    for key in ('title', 'intro', 'status', 'audience', 'source_repo', 'source_revision'):
        if not isinstance(data.get(key), str) or not data[key].strip(): errors.append(f'{key}: required text')
    if data.get('layout') not in contract['layouts']: errors.append('layout: unsupported Handbook layout')
    if not re.fullmatch(r'[a-f0-9]{7,40}', str(data.get('source_revision', ''))): errors.append('source_revision: Git commit hash required')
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
        for key in ('title', 'label', 'lead', 'audience', 'task'):
            if not isinstance(section.get(key), str) or not section[key].strip(): errors.append(f'{identifier}: {key} required')
        if section.get('standing') not in contract['standing']: errors.append(f'{identifier}: invalid standing')
        refs = section.get('sources')
        if not isinstance(refs, list) or not refs: errors.append(f'{identifier}: at least one source required')
        else:
            for ref in refs:
                if not isinstance(ref, dict) or not ref.get('label') or ref.get('path') not in sources: errors.append(f'{identifier}: source must name a declared source file')
        blocks = section.get('blocks')
        if not isinstance(blocks, list) or not blocks: errors.append(f'{identifier}: blocks required'); continue
        for block in blocks:
            if not isinstance(block, dict) or block.get('type') not in contract['blocks']: errors.append(f'{identifier}: invalid block'); continue
            kind = block['type']
            if kind in ('paragraph', 'notice', 'code') and (not isinstance(block.get('text'), str) or not block['text'].strip()): errors.append(f'{identifier}: {kind} needs text')
            if kind == 'code' and not block.get('language'): errors.append(f'{identifier}: code needs language')
            if kind == 'code' and block.get('verification') not in contract['verification']: errors.append(f'{identifier}: code needs a verification status')
            if kind == 'code' and block.get('verification') == 'tested' and not str(block.get('verification_note', '')).strip(): errors.append(f'{identifier}: tested code needs evidence')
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
    hero_links = data.get('hero_links')
    if not isinstance(hero_links, list) or not hero_links: errors.append('hero_links: nonempty list required')
    else:
        for link in hero_links:
            if not isinstance(link, dict) or not isinstance(link.get('id'), str) or link['id'] not in ids or not link.get('label'): errors.append('hero link: label and an existing section id required')
    return errors


def source_changes(data, checkout):
    """Compare the recorded revision to local HEAD, including uncommitted source edits."""
    checkout = Path(checkout)
    paths = data['source_files']
    revision = data['source_revision']
    def git(*args):
        result = subprocess.run(['git', '-C', str(checkout), *args], text=True, capture_output=True)
        if result.returncode: raise ValueError(result.stderr.strip() or 'Cannot compare source revision')
        return result.stdout
    for path in paths:
        try: git('cat-file', '-e', revision + ':' + path)
        except ValueError as exc: raise ValueError(f'Source missing at {revision}: {path}') from exc
    changed = set(git('diff', '--name-only', '-z', revision, 'HEAD', '--', *paths).split('\0')) - {''}
    for path in paths:
        if git('status', '--porcelain', '--untracked-files=all', '--', path).strip(): changed.add(path)
    reports = []
    for path in paths:
        if path not in changed: continue
        affected = [section['id'] for section in data.get('sections', []) if any(ref.get('path') == path for ref in section.get('sources', []))]
        reports.append(path + ' → ' + (', '.join(affected) if affected else '(no section references this source)'))
    return '\n'.join(reports)


def external_links(data):
    urls = {data['source_repo'].rstrip('/') + '/blob/HEAD/' + quote(path, safe='/') for path in data['source_files']}
    for section in data['sections']:
        for block in section['blocks']:
            if block['type'] == 'links':
                urls.update(item['url'] for item in block['items'] if item['url'].startswith('https://'))
    return sorted(urls)


def link_status(url):
    try:
        with urlopen(Request(url, method='HEAD', headers={'User-Agent': 'babb-handbook-check/1'}), timeout=8) as response:
            return 'ok', str(response.status)
    except HTTPError as exc:
        if exc.code in (404, 410): return 'broken', str(exc.code)
        return 'unverified', str(exc.code)
    except (URLError, OSError, TimeoutError) as exc:
        return 'unverified', str(exc)
