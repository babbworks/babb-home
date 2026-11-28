#!/usr/bin/env python3
"""Publish or snapshot Babb Telegraph notes; credentials remain outside the repo."""
import argparse, datetime, hashlib, html, json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / '_data' / 'telegraph'
PAGES = ROOT / '_telegraph'
TOKEN = Path.home() / '.config/babb-home/telegraph.env'
CATEGORIES = ('research', 'making', 'editorial')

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

def nodes(source):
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
                if re.match(r'^\d{2}-[^/]*\.md(?:#.*)?$', href):
                    number = int(href[:2]); match = next((r for r in register() if r.get('series') == 'creation' and r.get('series_order') == number), None)
                    href = match['telegraph_url'] if match else 'https://www.babb.tel/standards/stream/notes/?series=creation'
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

def index_nodes(rows):
    entries = []
    for row in sorted((r for r in rows if r.get('status') == 'live' and r.get('section') == 'stream'), key=lambda r: (r.get('date', ''), r.get('series_order', 0)), reverse=True):
        tags = [row['category']] + list(row.get('tags', []))
        # Series information is explicit and compatible with Telepatch's tag list.
        if row.get('series'): tags += ['series-' + row['series'], 'part-' + str(row['series_order']).zfill(2)]
        minutes = max(1, (row.get('word_count', 0) + 219) // 220)
        meta = ' — ' + row['date'] + ' · ' + str(minutes) + ' min · ' + ', '.join(tags)
        entries.append({'tag':'li','children':[{'tag':'a','attrs':{'href':row['telegraph_url']},'children':[row['title']]},meta,{'tag':'br'},row['excerpt']]})
    return [{'tag':'p','children':['Stream Notes: research, making and editorial writing.']}, {'tag':'ul','children':entries}, {'tag':'p','children':['Index generated by Telepatch. byline=plain collection=extra']}]

def update_index(row=None):
    index_path = json.loads((DATA / 'index.json').read_text())['stream']
    rows = register()
    if row and not any(r['id'] == row['id'] for r in rows): raise RuntimeError('Post is missing from local register')
    content = index_nodes(rows)
    # Preserve Telepatch's authored elsewhere entries when rebuilding the list.
    current = api('getPage', path=index_path, return_content='true')
    for node in current.get('content', []):
        if not isinstance(node, dict) or node.get('tag') != 'ul': continue
        for item in node.get('children', []):
            children = item.get('children', []) if isinstance(item, dict) else []
            before_break = []
            for child in children:
                if isinstance(child, dict) and child.get('tag') == 'br': break
                if isinstance(child, str): before_break.append(child)
            meta = ''.join(before_break).lower()
            if re.search(r'(?:^|[·, ])(?:site|web|nav)(?:,|$)', meta): content[1]['children'].append(item)
    api('editPage', access_token=token(), path=index_path, title='Stream Notes', author_name='Babb', author_url='https://www.babb.tel/standards/stream/notes/', content=json.dumps(content, ensure_ascii=False))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    post = sub.add_parser('post'); post.add_argument('file'); post.add_argument('--title', required=True); post.add_argument('--excerpt', required=True); post.add_argument('--section', default='stream', choices=['stream']); post.add_argument('--category', required=True, choices=CATEGORIES); post.add_argument('--tags', default=''); post.add_argument('--series', choices=['creation']); post.add_argument('--series-order', type=int); post.add_argument('--date', help='Original date YYYY-MM-DD'); post.add_argument('--dry-run', action='store_true')
    snap = sub.add_parser('snapshot'); snap.add_argument('id', nargs='?')
    index = sub.add_parser('index'); index.add_argument('id')
    edit = sub.add_parser('edit'); edit.add_argument('id'); edit.add_argument('file')
    args = parser.parse_args(); rows = register()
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
        source = Path(args.file).read_text(); content = nodes(source)
        if not content: raise SystemExit('Content is required')
        if row.get('tags'): content.insert(0, {'tag':'aside','children':[', '.join(row['tags'])]})
        content_json = json.dumps(content, ensure_ascii=False)
        if len(content_json.encode()) > 62000: raise SystemExit('Content exceeds Telegraph size limit')
        page = api('editPage', access_token=token(), path=row['telegraph_path'], title=row['title'], author_name='Babb', author_url='https://www.babb.tel/', content=content_json, return_content='true')
        snapshot(row, source, page); save(rows); print('Updated:', row['telegraph_url']); return
    if bool(args.series) != (args.series_order is not None) or (args.series_order is not None and args.series_order < 1): raise SystemExit('Provide both --series and a positive --series-order')
    source = Path(args.file).read_text(); content = nodes(source)
    if args.tags: content.insert(0, {'tag':'aside','children':[args.tags]})
    if not content or not args.title.strip() or not args.excerpt.strip(): raise SystemExit('Title, excerpt and content are required')
    content_json = json.dumps(content, ensure_ascii=False)
    if len(content_json.encode()) > 62000: raise SystemExit('Content exceeds Telegraph size limit')
    if args.dry_run: print('Ready:', args.title, '·', args.category, '·', len(content), 'blocks'); return
    # Persist a recovery record immediately after createPage; never retry uncertain sends blindly.
    page = api('createPage', access_token=token(), title=args.title, author_name='Babb', author_url='https://www.babb.tel/', content=content_json, return_content='true')
    row = {'id':'bn-' + hashlib.sha256(page['path'].encode()).hexdigest()[:12], 'title':args.title, 'excerpt':args.excerpt, 'section':args.section, 'category':args.category, 'tags':[t.strip() for t in args.tags.split(',') if t.strip()], 'date':args.date or datetime.date.today().isoformat(), 'telegraph_path':page['path'], 'telegraph_url':page['url'], 'status':'live', 'word_count': len(source.split())}
    if args.series: row.update(series=args.series, series_order=args.series_order)
    rows.append(row); save(rows)
    snapshot(row, source, page); save(rows)
    try: update_index(row)
    except Exception as exc:
        print('Index update failed; retry with: python3 scripts/publishing/telegraph.py index ' + row['id'], file=sys.stderr)
        raise SystemExit(str(exc))
    print('Published:', page['url'], '· local ID:', row['id'])

if __name__ == '__main__': main()
