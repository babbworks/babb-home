#!/usr/bin/env python3
"""Build the Stream visual catalogue from a pinned Stream checkout and an infographic export."""
import html
import json
import re
import subprocess
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = Path(__file__).resolve().parents[2]
STREAM = Path('/home/mp/make/stream')
REV = '3fd0deb1cd649d9d08b620669a21a5c72b250f38'
OUT = ROOT / 'assets/stream-visuals'
BASE = 'https://github.com/babbworks/stream/blob/' + REV + '/'


def source_bytes(path):
    return subprocess.check_output(['git', '-C', str(STREAM), 'show', REV + ':' + path])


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


def mockup(name):
    source = BeautifulSoup(source_bytes('docs/overview/interface/' + name + '.dc.html').decode('utf-8'), 'html.parser')
    data = values_from_source(source)
    header = ''.join(str(c) for c in source.helmet.contents)
    body = ''.join(render(c, data) for c in source.find('x-dc').children if getattr(c, 'name', '') != 'helmet')
    result = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">' + header + '</head><body>' + body + '</body></html>'
    if '{{' in result or '<sc-' in result: raise ValueError('Unresolved canvas template: ' + name)
    (OUT / 'embeds' / (name + '.html')).write_text(result)


def main():
    rows = []
    source = source_bytes('docs/kernel-model/DIAGRAMS.md').decode('utf-8')
    groups = re.findall(r'^## (\d+)\. ([^\n]+)\n\n```mermaid\n(.*?)\n```', source, re.M | re.S)
    if len(groups) != 8: raise SystemExit('Expected eight kernel diagrams')
    for number, title, code in groups:
        slug = 'kernel-' + number
        (OUT / 'diagrams' / (slug + '.mmd')).write_text(code + '\n')
        rows.append({'id':slug,'title':title,'group':'Kernel architecture','type':'diagram','file':'diagrams/'+slug+'.mmd','source':BASE+'docs/kernel-model/DIAGRAMS.md','status':'Historical design exploration, November 2026'})
    for name, slug, title in [('docs/overview/one-log.md','one-log-architecture','One Log architecture'),('docs/overview/stream-overview.md','stream-overview-architecture','Stream overview architecture')]:
        content = source_bytes(name).decode('utf-8'); code = re.search(r'```mermaid\n(.*?)\n```', content, re.S).group(1)
        (OUT / 'diagrams' / (slug+'.mmd')).write_text(code+'\n')
        rows.append({'id':slug,'title':title,'group':'Stream overviews','type':'diagram','file':'diagrams/'+slug+'.mmd','source':BASE+name,'status':'Historical overview, November 2026'})
    for name,title in [('now-agent-operator','Now: agent operator'),('the-64-acts','The 64 acts')]:
        mockup(name)
        rows.append({'id':name,'title':title,'group':'Interface mock-ups','type':'embed','file':'embeds/'+name+'.html','source':BASE+'docs/overview/interface/'+name+'.dc.html','status':'Static rendering of the original canvas mock-up'})
    for name,title in [('stream-bitpack-header-lab','Bitpack header lab'),('stream-caps-header-lab','Caps header lab'),('stream-grammar-header-lab','Grammar header lab'),('stream-views-time-slider-demo','Views time slider')]:
        (OUT / 'embeds' / (name+'.html')).write_bytes(source_bytes('docs/labs/' + name + '.html'))
        rows.append({'id':name,'title':title,'group':'Interactive labs','type':'embed','file':'embeds/'+name+'.html','source':BASE+'docs/labs/'+name+'.html','status':'Experimental prototype; not a frozen specification'})
    rows.append({'id':'unfolding-the-kernel','title':'Unfolding the Kernel','group':'Infographic','type':'embed','file':'embeds/unfolding-the-kernel.html','status':'Historical infographic export, November 2026','source_label':'Local HTML export of the referenced Claude artifact'})
    for row in rows:
        row['section'] = 'labs' if row['group'] == 'Interactive labs' else 'visuals'
    (ROOT / '_data/stream_visuals.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    for row in rows:
        d = ROOT / 'standards/stream' / row['section'] / row['id']; d.mkdir(parents=True,exist_ok=True)
        (d/'index.html').write_text('---\nlayout: stream-visual\ntitle: '+json.dumps(row['title'],ensure_ascii=False)+'\ncatalog_id: stream\ncatalog_section: '+row['section']+'\nvisual_id: '+row['id']+'\n---\n')
        if row['section'] == 'labs':
            legacy = ROOT / 'standards/stream/visuals' / row['id']; legacy.mkdir(parents=True,exist_ok=True)
            url = '/standards/stream/labs/' + row['id'] + '/'
            target = "{{ '" + url + "' | relative_url }}"
            (legacy/'index.html').write_text('---\nlayout: null\n---\n<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="0; url='+target+'"><link rel="canonical" href="'+target+'"><title>Moved to Stream Labs</title></head><body><p>This lab has moved. <a href="'+target+'">Open it in Stream Labs</a>.</p></body></html>\n')
    print('Built',len(rows),'visual pages')


if __name__ == '__main__': main()
