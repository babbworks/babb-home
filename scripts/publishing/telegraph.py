#!/usr/bin/env python3
"""Publish or snapshot Babb Telegraph notes; credentials remain outside the repo."""
import argparse, datetime, hashlib, html, json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / '_data' / 'telegraph'
PAGES = ROOT / '_telegraph'
TOKEN = Path.home() / '.config/babb-home/telegraph.env'
CATEGORIES = ('research', 'making', 'editorial')
NOTES_URLS = {
    'stream': 'https://www.babb.tel/standards/stream/notes/',
    'outstack': 'https://www.babb.tel/standards/outstack/notes/',
}

def api(method, **params):
    req = urllib.request.Request('https://api.telegra.ph/' + method, data=urllib.parse.urlencode(params).encode(), headers={'User-Agent': 'babb-notes/1'})
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.load(response)
    if not result.get('ok'):
        raise RuntimeError(result.get('error', 'Telegraph request failed'))
    return result['result']

def token():
    for line in TOKEN.read_text().splitlines():
        if line.startswith('TELEGRAPH_ACCESS_TOKEN='):
            return line.split('=', 1)[1].strip()
    raise SystemExit('Telegraph token missing')

def register():
    p = DATA / 'posts.json'
    return json.loads(p.read_text()) if p.exists() else []

def validate_sources(sources):
    if not isinstance(sources, list) or not sources:
        raise ValueError('Sources must be a nonempty JSON array')
    seen = set()
    for source in sources:
        if not isinstance(source, dict) or not all(source.get(k) for k in ('repository', 'path', 'revision', 'url', 'sha256')):
            raise ValueError('Every source requires repository, path, revision, url and sha256')
        if not re.fullmatch(r'[a-f0-9]{64}', source['sha256']): raise ValueError('Invalid source SHA-256')
        url = urllib.parse.urlparse(source['url'])
        if url.scheme != 'https' or not url.hostname: raise ValueError('Source URL must be an absolute HTTPS URL')
        key = (source['repository'], source['path'], source['revision'])
        if key in seen: raise ValueError('Duplicate source')
        seen.add(key)
    return sources

def source_nodes(sources):
    return [{'tag':'p', 'children':[{'tag':'a', 'attrs':{'href':s['url']}, 'children':['Source: ' + s['path']]}]} for s in sources]

def save(rows):
    DATA.mkdir(parents=True, exist_ok=True)
    p = DATA / 'posts.json'
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n')
    os.replace(tmp, p)

def snapshot(row, source=None, page=None):
    page = page or api('getPage', path=row['telegraph_path'], return_content='true')
    directory = PAGES / row['id']
    directory.mkdir(parents=True, exist_ok=True)
    blob = json.dumps(page, ensure_ascii=False, indent=2) + '\n'
    (directory / 'page.json').write_text(blob)
    if source is not None:
        (directory / 'source.md').write_text(source)
    row['content_hash'] = hashlib.sha256(blob.encode()).hexdigest()
    row['snapshot_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()

def nodes(source, source_url=None):
    """Convert Markdown to Telegraph nodes; tables travel as readable marked text."""
    import markdown
    from html.parser import HTMLParser
    class Convert(HTMLParser):
        allowed = {'p','h3','h4','strong','em','b','i','blockquote','pre','code','ul','ol','li','br','hr','a'}
        def __init__(self):
            super().__init__(convert_charrefs=True); self.root=[]; self.stack=[self.root]; self.table=None; self.row=None; self.cell=None
        def handle_starttag(self, tag, attrs):
            attrs=dict(attrs)
            if tag=='table': self.table=[]; return
            if self.table is not None:
                if tag=='tr': self.row=[]
                elif tag in ('th','td'): self.cell=[]
                return
            tag={'h1':'h3','h2':'h3','h5':'h4','h6':'h4'}.get(tag,tag)
            if tag not in self.allowed: return
            n={'tag':tag}; href=attrs.get('href','')
            if tag=='a' and href:
                if not source_url and re.match(r'^\d{2}-[^/]*\.md(?:#.*)?$', href):
                    number = int(href[:2]); match = next((r for r in register() if r.get('series') == 'creation' and r.get('series_order') == number), None)
                    href = match['telegraph_url'] if match else 'https://www.babb.tel/standards/stream/notes/?series=creation'
                if source_url: href = urllib.parse.urljoin(source_url, href)
                if href.startswith(('https://','http://')): n['attrs']={'href':href}
            if tag not in ('br','hr'): n['children']=[]
            self.stack[-1].append(n)
            if 'children' in n: self.stack.append(n['children'])
        def handle_endtag(self,tag):
            if self.table is not None:
                if tag in ('th','td') and self.cell is not None: self.row.append(''.join(self.cell)); self.cell=None
                elif tag=='tr' and self.row is not None: self.table.append(self.row); self.row=None
                elif tag=='table':
                    text='\n'.join(' | '.join(row) for row in self.table)
                    self.stack[-1].append({'tag':'pre','children':['babb-table/1\n'+json.dumps(self.table,ensure_ascii=False)+'\n'+text]}); self.table=None
                return
            tag={'h1':'h3','h2':'h3','h5':'h4','h6':'h4'}.get(tag,tag)
            if tag in self.allowed and tag not in ('br','hr') and len(self.stack)>1:self.stack.pop()
        def handle_startendtag(self,tag,attrs): self.handle_starttag(tag,attrs)
        def handle_data(self,data):
            if self.table is not None:
                if self.cell is not None:self.cell.append(data)
            else:self.stack[-1].append(data)
    source = re.sub(r'^# [^\n]+\n+', '', source, count=1)
    parser=Convert(); parser.feed(markdown.markdown(source,extensions=['tables','fenced_code'])); return parser.root

def index_nodes(rows, section='stream'):
    entries = []
    for row in sorted((r for r in rows if r.get('status') == 'live' and r.get('section') == section), key=lambda r: (r.get('date', ''), r.get('series_order', 0)), reverse=True):
        tags = [row['category']] + list(row.get('tags', []))
        # Series information is explicit and compatible with Telepatch's tag list.
        if row.get('series'): tags += ['series-' + row['series'], 'part-' + str(row['series_order']).zfill(2)]
        minutes = max(1, (row.get('word_count', 0) + 219) // 220)
        meta = ' — ' + row['date'] + ' · ' + str(minutes) + ' min · ' + ', '.join(tags)
        entries.append({'tag':'li','children':[{'tag':'a','attrs':{'href':row['telegraph_url']},'children':[row['title']]},meta,{'tag':'br'},row['excerpt']]})
    label = 'Stream' if section == 'stream' else section.capitalize()
    return [{'tag':'p','children':[f'{label} Notes: research, making and editorial writing.']}, {'tag':'ul','children':entries}, {'tag':'p','children':['Index generated by Telepatch. byline=plain collection=extra']}]

def update_index(row=None, check_only=False):
    section = row.get('section', 'stream') if row else 'stream'
    index_file = DATA / 'index.json'
    indices = json.loads(index_file.read_text())
    index_path = indices.get(section)
    if not index_path:
        if check_only:
            raise RuntimeError(f'No Telegraph index registered for {section}; create it before publishing')
        notes_url = NOTES_URLS.get(section, f'https://www.babb.tel/standards/{section}/notes/')
        label = 'Stream' if section == 'stream' else section.capitalize()
        initial = [{'tag':'p','children':[f'{label} Notes: research, making and editorial writing.']}, {'tag':'ul','children':[]}, {'tag':'p','children':['Index generated by Telepatch. byline=plain collection=extra']}]
        created = api('createPage', access_token=token(), title=f'{label} Notes', author_name='Babb', author_url=notes_url, content=json.dumps(initial, ensure_ascii=False), return_content='true')
        index_path = created['path']
        indices[section] = index_path
        index_file.write_text(json.dumps(indices, ensure_ascii=False, indent=2) + '\n')
    rows = register()
    if row and row.get('id') and not any(r['id'] == row['id'] for r in rows): raise RuntimeError('Post is missing from local register')
    content = index_nodes(rows, section)
    # Preserve Telepatch's authored elsewhere entries when rebuilding the list.
    current = api('getPage', path=index_path, return_content='true')
    known = {urllib.parse.urlparse(r['telegraph_url']).path.strip('/') for r in rows if r.get('telegraph_url')}
    for node in current.get('content', []):
        if not isinstance(node, dict) or node.get('tag') != 'ul': continue
        for item in node.get('children', []):
            children = item.get('children', []) if isinstance(item, dict) else []
            before_break = []
            for child in children:
                if isinstance(child, dict) and child.get('tag') == 'br': break
                if isinstance(child, str): before_break.append(child)
            meta = ''.join(before_break).lower()
            links = [c.get('attrs', {}).get('href', '') for c in children if isinstance(c, dict) and c.get('tag') == 'a']
            if links and not re.search(r'(?:^|[·, ])(?:site|web|nav)(?:,|$)', meta):
                url = urllib.parse.urlparse(urllib.parse.urljoin('https://telegra.ph/', links[0]))
                if url.hostname == 'telegra.ph' and url.path.strip('/') not in known:
                    raise RuntimeError('Live index contains an unregistered post; reconcile before rebuilding: ' + url.path)
            if re.search(r'(?:^|[·, ])(?:site|web|nav)(?:,|$)', meta): content[1]['children'].append(item)
    if not check_only:
        label = 'Stream' if section == 'stream' else section.capitalize()
        notes_url = NOTES_URLS.get(section, f'https://www.babb.tel/standards/{section}/notes/')
        api('editPage', access_token=token(), path=index_path, title=f'{label} Notes', author_name='Babb', author_url=notes_url, content=json.dumps(content, ensure_ascii=False))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    post = sub.add_parser('post'); post.add_argument('file'); post.add_argument('--title', required=True); post.add_argument('--excerpt', required=True); post.add_argument('--section', default='stream', choices=['stream', 'outstack']); post.add_argument('--category', required=True, choices=CATEGORIES); post.add_argument('--tags', default=''); post.add_argument('--series'); post.add_argument('--series-order', type=int); post.add_argument('--date', help='Original date YYYY-MM-DD'); post.add_argument('--source-path'); post.add_argument('--source-revision'); post.add_argument('--source-url'); post.add_argument('--source-sha256'); post.add_argument('--sources', help='JSON array of complete source records'); post.add_argument('--adapted', action='store_true'); post.add_argument('--creator', default='unknown', help='Evidence-based human or AI attribution'); post.add_argument('--dry-run', action='store_true')
    check = sub.add_parser('check'); check.add_argument('--section', default='stream', choices=['stream', 'outstack'])
    snap = sub.add_parser('snapshot'); snap.add_argument('id', nargs='?')
    index = sub.add_parser('index'); index.add_argument('id')
    edit = sub.add_parser('edit'); edit.add_argument('id'); edit.add_argument('file')
    args = parser.parse_args(); rows = register()
    if args.command == 'check':
        update_index({'section': args.section}, check_only=True); print('Index is safe to update:', args.section); return
    if args.command == 'index':
        row = next ( (r for r in rows if r['id'] == args.id), None)
        if not row: raise SystemExit('No matching post')
        update_index(row); print('Index updated:', row['id']); return
    if args.command == 'snapshot':
        selected = [r for r in rows if not args.id or r['id'] == args.id]
        if not selected: raise SystemExit('No matching posts')
        for row in selected: snapshot(row)
        save(rows); print('Snapshots refreshed:', len(selected)); return
    if args.command == 'edit':
        row = next((r for r in rows if r['id'] == args.id), None)
        if not row: raise SystemExit('No matching post')
        source = Path(args.file).read_text(); content = nodes(source, row.get('source_url'))
        if row.get('sources'):
            content[0:0] = source_nodes(validate_sources(row['sources']))
        elif row.get('source_url'):
            content.insert(0, {'tag':'p', 'children':[{'tag':'a', 'attrs':{'href':row['source_url']}, 'children':['Source document']}]})
        if row.get('creator') and row['creator'] != 'unknown':
            content.insert(0, {'tag':'p', 'children':['Created by: ' + row['creator']]})
        if not content: raise SystemExit('Content is required')
        if row.get('tags'): content.insert(0, {'tag':'aside','children':[', '.join(row['tags'])]})
        content_json = json.dumps(content, ensure_ascii=False)
        if len(content_json.encode()) > 62000: raise SystemExit('Content exceeds Telegraph size limit')
        page = api('editPage', access_token=token(), path=row['telegraph_path'], title=row['title'], author_name='Babb', author_url='https://www.babb.tel/', content=content_json, return_content='true')
        row['post_source_sha256'] = hashlib.sha256(source.encode()).hexdigest()
        snapshot(row, source, page); save(rows); print('Updated:', row['telegraph_url']); return
    if bool(args.series) != (args.series_order is not None) or (args.series_order is not None and args.series_order < 1): raise SystemExit('Provide both --series and a positive --series-order')
    if args.series and not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', args.series): raise SystemExit('Series must be lowercase kebab-case')
    try: sources = validate_sources(json.loads(Path(args.sources).read_text())) if args.sources else []
    except (ValueError, OSError) as exc: raise SystemExit(str(exc))
    if sources and not args.source_path:
        args.source_path, args.source_revision, args.source_url, args.source_sha256 = (sources[0][k] for k in ('path', 'revision', 'url', 'sha256'))
    if args.adapted and not sources and (not args.source_url or not args.source_sha256): raise SystemExit('Adaptations require source records or the primary source URL and SHA-256')
    if args.source_sha256 and not re.fullmatch(r'[a-f0-9]{64}', args.source_sha256): raise SystemExit('Invalid source SHA-256')
    if args.source_path and any(r.get('source_path') == args.source_path and r.get('status') == 'live' for r in rows): raise SystemExit('Source already published; edit or reconcile its existing post')
    source = Path(args.file).read_text(); content = nodes(source, args.source_url)
    if sources and not args.adapted and hashlib.sha256(source.encode()).hexdigest() != sources[0]['sha256']:
        raise SystemExit('Verbatim post does not match primary source SHA-256')
    if sources:
        content[0:0] = source_nodes(sources)
    elif args.source_url:
        content.insert(0, {'tag':'p', 'children':[{'tag':'a', 'attrs':{'href':args.source_url}, 'children':['Source document']}]})
    if args.creator != 'unknown':
        content.insert(0, {'tag':'p', 'children':['Created by: ' + args.creator]})
    if args.tags: content.insert(0, {'tag':'aside','children':[args.tags]})
    if not content or not args.title.strip() or not args.excerpt.strip(): raise SystemExit('Title, excerpt and content are required')
    content_json = json.dumps(content, ensure_ascii=False)
    if len(content_json.encode()) > 62000: raise SystemExit('Content exceeds Telegraph size limit')
    if args.dry_run: print('Ready:', args.title, '·', args.category, '·', len(content), 'blocks'); return
    update_index({'section': args.section}, check_only=True)
    # Persist a recovery record immediately after createPage; never retry uncertain sends blindly.
    page = api('createPage', access_token=token(), title=args.title, author_name='Babb', author_url='https://www.babb.tel/', content=content_json, return_content='true')
    row = {'id':'bn-' + hashlib.sha256(page['path'].encode()).hexdigest()[:12], 'title':args.title, 'excerpt':args.excerpt, 'section':args.section, 'category':args.category, 'tags':[t.strip() for t in args.tags.split(',') if t.strip()], 'date':args.date or datetime.date.today().isoformat(), 'telegraph_path':page['path'], 'telegraph_url':page['url'], 'status':'live', 'word_count': len(source.split())}
    if args.series: row.update(series=args.series, series_order=args.series_order)
    if args.source_path: row['source_path'] = args.source_path
    if args.source_revision: row['source_revision'] = args.source_revision
    if args.source_url: row['source_url'] = args.source_url
    if sources: row['sources'] = sources
    row['creator'] = args.creator
    row['publication_kind'] = 'adaptation' if args.adapted else 'verbatim'
    row['post_source_sha256'] = hashlib.sha256(source.encode()).hexdigest()
    row['source_sha256'] = args.source_sha256 or row['post_source_sha256']
    if not sources and args.source_path and args.source_revision and args.source_url and args.section == 'stream':
        row['sources'] = [{'repository':'babbworks/stream', 'path':args.source_path, 'revision':args.source_revision, 'url':args.source_url, 'sha256':row['source_sha256']}]
    rows.append(row); save(rows)
    snapshot(row, source, page); save(rows)
    try: update_index(row)
    except Exception as exc:
        print('Index update failed; retry with: python3 scripts/publishing/telegraph.py index ' + row['id'], file=sys.stderr)
        raise SystemExit(str(exc))
    print('Published:', page['url'], '· local ID:', row['id'])

if __name__ == '__main__': main()
