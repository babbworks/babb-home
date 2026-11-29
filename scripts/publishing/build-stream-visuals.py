#!/usr/bin/env python3
"""Build the Stream visual catalogue from the Stream repository's default branch.

Run it with `scripts/babb-home sync stream`. Source links follow the default
branch; `--check` rebuilds and reports displayed files that no longer match.
"""
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag



def values_from_source(source):
    code = source.find('script', attrs={'data-dc-script': True}).string
    js = 'class DCLogic {}\n' + code + '\nprocess.stdout.write(JSON.stringify(new Component().renderVals()));'
    return json.loads(subprocess.check_output(['node', '-e', js], text=True))


def value(expression, scope):
    pieces = expression.strip().split('.')
    current = scope
    for piece in pieces:
        current = current[piece]
    return current


def interpolate(text, scope):
    return re.sub(r'\{\{\s*([\w.]+)\s*\}\}', lambda m: str(value(m.group(1), scope)), text)


def render(node, scope):
    if isinstance(node, NavigableString): return html.escape(interpolate(str(node), scope), quote=False)
    if not isinstance(node, Tag): return ''
    if node.name == 'sc-for':
        items = value(re.fullmatch(r'\{\{\s*([\w.]+)\s*\}\}', node['list']).group(1), scope)
        return ''.join(''.join(render(c, {**scope, node['as']: item}) for c in node.children) for item in items)
    if node.name == 'sc-if':
        condition = re.fullmatch(r'\{\{\s*([\w.]+)\s*\}\}', node['value']).group(1)
        return ''.join(render(c, scope) for c in node.children) if value(condition, scope) else ''
    attrs = []
    for key, val in node.attrs.items():
        if isinstance(val, list): val = ' '.join(val)
        attrs.append(' ' + key + '="' + html.escape(interpolate(str(val), scope), quote=True) + '"')
    opening = '<' + node.name + ''.join(attrs) + '>'
    if node.name in {'br', 'hr', 'img', 'input', 'meta', 'link'}: return opening
    return opening + ''.join(render(c, scope) for c in node.children) + '</' + node.name + '>'


def mockup(stream, name):
    source = BeautifulSoup((stream / 'docs/overview/interface' / (name + '.dc.html')).read_text(), 'html.parser')
    data = values_from_source(source)
    header = ''.join(str(c) for c in source.helmet.contents)
    body = ''.join(render(c, data) for c in source.find('x-dc').children if getattr(c, 'name', '') != 'helmet')
    result = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">' + header + '</head><body>' + body + '</body></html>'
    if '{{' in result or '<sc-' in result: raise ValueError('Unresolved canvas template: ' + name)
    return result


def build(stream, root, repository):
    """Write the catalogue, its displayed files and their pages under `root`."""
    stream, root = Path(stream), Path(root)
    out = root / 'assets/stream-visuals'
    base = 'https://github.com/' + repository + '/blob/HEAD/'
    written = []

    def emit(path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode('utf-8'))
        written.append(path.relative_to(root))

    rows = []
    source = (stream / 'docs/kernel-model/DIAGRAMS.md').read_text()
    groups = re.findall(r'^## (\d+)\. ([^\n]+)\n\n```mermaid\n(.*?)\n```', source, re.M | re.S)
    if len(groups) != 8: raise SystemExit('Expected eight kernel diagrams')
    for number, title, code in groups:
        slug = 'kernel-' + number
        emit(out / 'diagrams' / (slug + '.mmd'), code + '\n')
        rows.append({'id':slug,'title':title,'group':'Kernel architecture','type':'diagram','file':'diagrams/'+slug+'.mmd','source':base+'docs/kernel-model/DIAGRAMS.md','status':'Historical design exploration, November 2026'})
    for name, slug, title in [('docs/overview/one-log.md','one-log-architecture','One Log architecture'),('docs/overview/stream-overview.md','stream-overview-architecture','Stream overview architecture')]:
        content = (stream / name).read_text(); code = re.search(r'```mermaid\n(.*?)\n```', content, re.S).group(1)
        emit(out / 'diagrams' / (slug+'.mmd'), code+'\n')
        rows.append({'id':slug,'title':title,'group':'Stream overviews','type':'diagram','file':'diagrams/'+slug+'.mmd','source':base+name,'status':'Historical overview, November 2026'})
    for name,title in [('now-agent-operator','Now: agent operator'),('the-64-acts','The 64 acts')]:
        emit(out / 'embeds' / (name + '.html'), mockup(stream, name))
        rows.append({'id':name,'title':title,'group':'Interface mock-ups','type':'embed','file':'embeds/'+name+'.html','source':base+'docs/overview/interface/'+name+'.dc.html','status':'Static rendering of the original canvas mock-up'})
    for name,title in [('stream-bitpack-header-lab','Bitpack header lab'),('stream-caps-header-lab','Caps header lab'),('stream-grammar-header-lab','Grammar header lab'),('stream-views-time-slider-demo','Views time slider')]:
        emit(out / 'embeds' / (name+'.html'), (stream / 'docs/labs' / (name+'.html')).read_bytes())
        rows.append({'id':name,'title':title,'group':'Interactive labs','type':'embed','file':'embeds/'+name+'.html','source':base+'docs/labs/'+name+'.html','status':'Experimental prototype; not a frozen specification'})
    rows.append({'id':'unfolding-the-kernel','title':'Unfolding the Kernel','group':'Infographic','type':'embed','file':'embeds/unfolding-the-kernel.html','status':'Historical infographic export, November 2026','source_label':'Local HTML export of the referenced Claude artifact'})
    emit(root / '_data/stream_visuals.json', json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    for row in rows:
        emit(root / 'standards/stream/visuals' / row['id'] / 'index.html', '---\nlayout: stream-visual\ntitle: '+json.dumps(row['title'],ensure_ascii=False)+'\ncatalog_id: stream\ncatalog_section: visuals\nvisual_id: '+row['id']+'\n---\n')
    print('Built', len(rows), 'visual pages', file=sys.stderr)
    return written


def drift(stream, root, repository):
    """Names of built files under `root` that differ from a fresh build."""
    root = Path(root)
    with tempfile.TemporaryDirectory() as temp:
        fresh = Path(temp)
        problems = []
        for name in build(stream, fresh, repository):
            copy = root / name
            if not copy.is_file():
                problems.append('missing copy: ' + name.as_posix())
            elif copy.read_bytes() != (fresh / name).read_bytes():
                problems.append('differs from source: ' + name.as_posix())
    return problems


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import sources
    raise SystemExit(sources.main(['stream', *sys.argv[1:]]))
