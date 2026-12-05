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
    'bitpads': 'https://www.babb.tel/products/bitpads/notes/',
    'bitledger': 'https://www.babb.tel/products/bitledger/notes/',
    'mach': 'https://www.babb.tel/products/mach/notes/',
    'machine-flows': 'https://www.babb.tel/products/machine-flows/notes/',
}
SECTIONS = ('stream', 'outstack', 'workwarrior', 'company', 'bitpads', 'bitledger', 'mach', 'machine-flows')
# Index page titles; sections not listed are capitalized.
LABELS = {'stream': 'Stream', 'mach': 'mach', 'machine-flows': 'machine-flows'}

def section_label(section):
    return LABELS.get(section, section.capitalize())
SITE_URL = 'https://www.babb.tel'
TELEGRAPH_IMAGE_DIR = 'assets/telegraph'
QUEUE_STATUSES = ('draft', 'queued', 'approved', 'published', 'held')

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

def hosted(rows):
    """Rows with a Telegraph page. Native rows live on the site (docs/publishing/native-posts.md)."""
    return [r for r in rows if r.get('source') != 'native']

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

def resolve_image_src(src, post_id=None):
    """Absolute URL for a Markdown image source.

    Absolute http(s) URLs pass through unchanged. Site-absolute paths
    ('/assets/...') resolve against SITE_URL. Relative paths resolve
    against the site copy at assets/telegraph/<post-id>/<basename>; the
    site copy is canonical, so a relative image needs a post id.
    """
    if not src:
        raise ValueError('Image without a source URL')
    if src.startswith(('https://', 'http://')):
        return src
    if src.startswith('data:'):
        raise ValueError('data: image URLs are not supported; host the image on the site instead')
    if src.startswith('/'):
        return SITE_URL + src
    if not post_id:
        raise ValueError(f"Relative image '{src}' needs a post id; place the site copy at {TELEGRAPH_IMAGE_DIR}/<post-id>/ and convert with that post id")
    filename = urllib.parse.urlparse(src).path.rsplit('/', 1)[-1]
    if not filename:
        raise ValueError(f"Relative image '{src}' has no file name")
    return f"{SITE_URL}/{TELEGRAPH_IMAGE_DIR}/{post_id}/{urllib.parse.quote(filename)}"

def relative_image_srcs(source):
    """Relative (site-copy) image sources in Markdown, in document order."""
    return [s for s in re.findall(r'!\[[^\]]*\]\(([^)\s]+)', source)
            if not s.startswith(('https://', 'http://', '/', 'data:'))]

def queue_file():
    return DATA / 'queue.json'

def load_queue():
    p = queue_file()
    if not p.exists():
        return {'version': 1, 'items': []}
    data = json.loads(p.read_text())
    if not isinstance(data, dict) or not isinstance(data.get('items'), list):
        raise ValueError('Queue file must be a JSON object with an items array')
    return data

def save_queue(data):
    DATA.mkdir(parents=True, exist_ok=True)
    p = queue_file()
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    os.replace(tmp, p)

def find_queue_row(data, queue_id):
    return next((r for r in data.get('items', []) if r.get('id') == queue_id), None)

def validate_queue_row(row):
    if not isinstance(row, dict) or not row.get('id'):
        raise ValueError('Queue row requires an id')
    if row.get('status') not in QUEUE_STATUSES:
        raise ValueError(f"Queue row {row.get('id')} has invalid status {row.get('status')!r}")
    if row.get('source_sha256') and not re.fullmatch(r'[a-f0-9]{64}', row['source_sha256']):
        raise ValueError(f"Queue row {row.get('id')} has an invalid source SHA-256")
    if row.get('section') and row['section'] not in SECTIONS:
        raise ValueError(f"Queue row {row.get('id')} has an unknown section")
    if row.get('category') and row['category'] not in CATEGORIES:
        raise ValueError(f"Queue row {row.get('id')} has an unknown category")
    return row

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

def nodes(source, source_url=None, post_id=None, skip_relative_images=False):
    """Convert Markdown to Telegraph nodes; tables travel as readable marked text.

    Markdown images become Telegraph img nodes with absolute URLs, hoisted
    to the top level in document order (an inline image lands just after
    its paragraph). Relative image paths resolve against the site copy at
    assets/telegraph/<post-id>/, so they need post_id; pass
    skip_relative_images to omit them for a first-pass create. Alt text is
    not carried: Telegraph img nodes have no alt field.
    """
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
            if tag=='img':
                src=attrs.get('src','')
                if skip_relative_images and not src.startswith(('https://','http://','/','data:')): return
                self.root.append({'tag':'img','attrs':{'src':resolve_image_src(src, post_id)}})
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
    parser=Convert(); parser.feed(markdown.markdown(source,extensions=['tables','fenced_code']))
    # An image-only paragraph leaves an empty <p> once its img node is hoisted out; drop it.
    return [n for n in parser.root if not (isinstance(n, dict) and n.get('tag')=='p' and not any(isinstance(c, dict) or (isinstance(c, str) and c.strip()) for c in n.get('children', [])))]

def index_nodes(rows, section='stream'):
    entries = []
    for row in sorted((r for r in hosted(rows) if r.get('status') == 'live' and r.get('section') == section), key=lambda r: (r.get('date', ''), r.get('series_order', 0)), reverse=True):
        tags = [row['category']] + list(row.get('tags', []))
        # Series information is explicit and compatible with Telepatch's tag list.
        if row.get('series'): tags += ['series-' + row['series'], 'part-' + str(row['series_order']).zfill(2)]
        minutes = max(1, (row.get('word_count', 0) + 219) // 220)
        meta = ' — ' + row['date'] + ' · ' + str(minutes) + ' min · ' + ', '.join(tags)
        entries.append({'tag':'li','children':[{'tag':'a','attrs':{'href':row['telegraph_url']},'children':[row['title']]},meta,{'tag':'br'},row['excerpt']]})
    label = section_label(section)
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
        label = section_label(section)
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
        label = section_label(section)
        notes_url = NOTES_URLS.get(section, f'https://www.babb.tel/standards/{section}/notes/')
        api('editPage', access_token=token(), path=index_path, title=f'{label} Notes', author_name='Babb', author_url=notes_url, content=json.dumps(content, ensure_ascii=False))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    post = sub.add_parser('post'); post.add_argument('file'); post.add_argument('--title', help='Required unless an approved queue row proposes one'); post.add_argument('--excerpt', help='Required unless an approved queue row proposes one'); post.add_argument('--section', default=None, choices=list(SECTIONS)); post.add_argument('--category', choices=CATEGORIES, help='Required unless an approved queue row proposes one'); post.add_argument('--tags', default=''); post.add_argument('--series'); post.add_argument('--series-order', type=int); post.add_argument('--date', help='Original date YYYY-MM-DD'); post.add_argument('--source-path'); post.add_argument('--source-revision'); post.add_argument('--source-url'); post.add_argument('--source-sha256'); post.add_argument('--sources', help='JSON array of complete source records'); post.add_argument('--adapted', action='store_true'); post.add_argument('--creator', default=None, help='Evidence-based human or AI attribution'); post.add_argument('--from-queue', help='Queue row id; refuses unless the row is approved'); post.add_argument('--dry-run', action='store_true')
    queue = sub.add_parser('queue', help='Publication queue: list, approve, hold'); qsub = queue.add_subparsers(dest='queue_command', required=True)
    qsub.add_parser('list')
    qapprove = qsub.add_parser('approve', help='Record owner approval for a queue row'); qapprove.add_argument('id'); qapprove.add_argument('--approver', required=True, help='Name of the approver: Morgen or a named delegate. Recorded, not verified: the code cannot check who typed it.')
    qhold = qsub.add_parser('hold'); qhold.add_argument('id'); qhold.add_argument('--note', default='')
    check = sub.add_parser('check'); check.add_argument('--section', default='stream', choices=list(SECTIONS))
    snap = sub.add_parser('snapshot'); snap.add_argument('id', nargs='?')
    index = sub.add_parser('index'); index.add_argument('id')
    edit = sub.add_parser('edit'); edit.add_argument('id'); edit.add_argument('file')
    args = parser.parse_args(); rows = register()
    if args.command == 'queue':
        data = load_queue()
        if args.queue_command == 'list':
            for row in data['items']:
                print(f"{row.get('id')}  {row.get('status')}  {row.get('section','')}/{row.get('category','')}  {row.get('title','') or row.get('source_path','')}")
            if not data['items']: print('Queue is empty.')
            return
        row = find_queue_row(data, args.id)
        if not row: raise SystemExit('No queue row: ' + args.id)
        if args.queue_command == 'approve':
            if row.get('status') == 'published': raise SystemExit(f"Queue row {args.id} is already published; it cannot be approved again")
            if row.get('status') == 'approved': raise SystemExit(f"Queue row {args.id} is already approved by {row.get('approver')} at {row.get('approved_at')}")
            row['status'] = 'approved'; row['approver'] = args.approver; row['approved_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
            save_queue(data); print(f"Approved: {args.id} by {args.approver}"); return
        if args.queue_command == 'hold':
            if row.get('status') == 'published': raise SystemExit(f"Queue row {args.id} is already published; it cannot be held")
            row['status'] = 'held'
            if args.note: row['hold_note'] = args.note
            save_queue(data); print(f"Held: {args.id}"); return
    if args.command == 'check':
        update_index({'section': args.section}, check_only=True); print('Index is safe to update:', args.section); return
    if args.command == 'index':
        row = next ( (r for r in rows if r['id'] == args.id), None)
        if not row: raise SystemExit('No matching post')
        update_index(row); print('Index updated:', row['id']); return
    if args.command == 'snapshot':
        selected = [r for r in hosted(rows) if not args.id or r['id'] == args.id]
        if not selected: raise SystemExit('No matching posts')
        for row in selected: snapshot(row)
        save(rows); print('Snapshots refreshed:', len(selected)); return
    if args.command == 'edit':
        row = next((r for r in rows if r['id'] == args.id), None)
        if not row: raise SystemExit('No matching post')
        if row.get('source') == 'native': raise SystemExit(f"{args.id} lives on the site: edit {row.get('source_path')}, then run scripts/babb-home note register")
        source = Path(args.file).read_text(); content = nodes(source, row.get('source_url'), post_id=row['id'])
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
    # Queue gate: runs before any live call. A row must be approved before
    # its post is created; the row's proposals fill options the command
    # line did not give. Command-line flags win over the row.
    queue_row = None; queue_data = None
    if args.from_queue:
        queue_data = load_queue()
        queue_row = find_queue_row(queue_data, args.from_queue)
        if not queue_row: raise SystemExit('No queue row: ' + args.from_queue)
        if queue_row.get('status') != 'approved':
            raise SystemExit(f"Queue row {args.from_queue} is '{queue_row.get('status')}', not 'approved'; only the owner (Morgen or a named delegate) may approve it with: python3 scripts/publishing/telegraph.py queue approve {args.from_queue} --approver NAME. Refusing to publish.")
        try: validate_queue_row(queue_row)
        except ValueError as exc: raise SystemExit(str(exc))
        if not args.title: args.title = queue_row.get('title')
        if not args.excerpt: args.excerpt = queue_row.get('excerpt')
        if not args.section: args.section = queue_row.get('section')
        if not args.category: args.category = queue_row.get('category')
        if not args.tags and queue_row.get('tags'): args.tags = ', '.join(queue_row['tags'])
        if not args.series: args.series = queue_row.get('series')
        if args.series_order is None: args.series_order = queue_row.get('series_order')
        if not args.creator: args.creator = queue_row.get('creator')
        if not args.source_path: args.source_path = queue_row.get('source_path')
        if not args.source_revision: args.source_revision = queue_row.get('source_revision')
        if not args.source_sha256: args.source_sha256 = queue_row.get('source_sha256')
    if not args.section: args.section = 'stream'
    if not args.creator: args.creator = 'unknown'
    if not args.category: raise SystemExit('Provide --category or an approved queue row that proposes one')
    if bool(args.series) != (args.series_order is not None) or (args.series_order is not None and args.series_order < 1): raise SystemExit('Provide both --series and a positive --series-order')
    if args.series and not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', args.series): raise SystemExit('Series must be lowercase kebab-case')
    try: sources = validate_sources(json.loads(Path(args.sources).read_text())) if args.sources else []
    except (ValueError, OSError) as exc: raise SystemExit(str(exc))
    if sources and not args.source_path:
        args.source_path, args.source_revision, args.source_url, args.source_sha256 = (sources[0][k] for k in ('path', 'revision', 'url', 'sha256'))
    if args.adapted and not sources and (not args.source_url or not args.source_sha256): raise SystemExit('Adaptations require source records or the primary source URL and SHA-256')
    if args.source_sha256 and not re.fullmatch(r'[a-f0-9]{64}', args.source_sha256): raise SystemExit('Invalid source SHA-256')
    if args.source_path and any(r.get('source_path') == args.source_path and r.get('status') == 'live' for r in rows): raise SystemExit('Source already published; edit or reconcile its existing post')
    source = Path(args.file).read_text()
    if sources and not args.adapted and hashlib.sha256(source.encode()).hexdigest() != sources[0]['sha256']:
        raise SystemExit('Verbatim post does not match primary source SHA-256')
    def build_content(post_id=None, skip_relative_images=False):
        content = nodes(source, args.source_url, post_id=post_id, skip_relative_images=skip_relative_images)
        if sources:
            content[0:0] = source_nodes(sources)
        elif args.source_url:
            content.insert(0, {'tag':'p', 'children':[{'tag':'a', 'attrs':{'href':args.source_url}, 'children':['Source document']}]})
        if args.creator != 'unknown':
            content.insert(0, {'tag':'p', 'children':['Created by: ' + args.creator]})
        if args.tags: content.insert(0, {'tag':'aside','children':[args.tags]})
        if not content or not args.title or not args.title.strip() or not args.excerpt or not args.excerpt.strip(): raise SystemExit('Title, excerpt and content are required')
        content_json = json.dumps(content, ensure_ascii=False)
        if len(content_json.encode()) > 62000: raise SystemExit('Content exceeds Telegraph size limit')
        return content, content_json
    # Relative images need the post id, which only exists after createPage.
    # First pass converts without them; the second pass, below, puts them back.
    pending_images = False
    try:
        content, content_json = build_content()
    except ValueError as exc:
        if not str(exc).startswith('Relative image'): raise
        pending_images = True
        content, content_json = build_content(skip_relative_images=True)
    if args.dry_run and pending_images:
        raise SystemExit('Relative image(s) ' + ', '.join(relative_image_srcs(source)) + ' cannot be resolved in a dry run: the post id does not exist yet. Preview the img node with: python3 -c "import sys; sys.path.insert(0, \'scripts/publishing\'); import telegraph, json; print(json.dumps([n for n in telegraph.nodes(open(\'draft.md\').read(), post_id=\'bn-0123456789ab\') if n.get(\'tag\')==\'img\')], indent=2))"')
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
    if pending_images:
        content, content_json = build_content(post_id=row['id'])
        missing = [f"{TELEGRAPH_IMAGE_DIR}/{row['id']}/{urllib.parse.urlparse(s).path.rsplit('/', 1)[-1]}" for s in relative_image_srcs(source) if not (ROOT / TELEGRAPH_IMAGE_DIR / row['id'] / urllib.parse.urlparse(s).path.rsplit('/', 1)[-1]).exists()]
        if missing:
            print('Warning: site copy missing, Telegraph page links to it anyway: ' + ', '.join(missing) + ' — add the file(s) and deploy.', file=sys.stderr)
        page = api('editPage', access_token=token(), path=row['telegraph_path'], title=row['title'], author_name='Babb', author_url='https://www.babb.tel/', content=content_json, return_content='true')
    snapshot(row, source, page); save(rows)
    if queue_row is not None:
        queue_row['status'] = 'published'; queue_row['post_id'] = row['id']; queue_row['published_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        save_queue(queue_data)
    try: update_index(row)
    except Exception as exc:
        print('Index update failed; retry with: python3 scripts/publishing/telegraph.py index ' + row['id'], file=sys.stderr)
        raise SystemExit(str(exc))
    print('Published:', page['url'], '· local ID:', row['id'])

if __name__ == '__main__': main()
