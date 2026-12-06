#!/usr/bin/env python3
"""Check Handbook links and required elements in a built Jekyll site."""
import json
import os
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids = set(); self.links = []; self.depth = 0; self.code = 0; self.copy = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'): self.ids.add(attrs['id'])
        if self.depth == 0 and 'handbook-page' in attrs.get('class', '').split(): self.depth = 1; return
        if not self.depth: return
        if tag == 'a' and attrs.get('href'): self.links.append(attrs['href'])
        if tag == 'code' and self.depth: self.code += 1
        if tag == 'button' and 'data-handbook-copy' in attrs: self.copy += 1
        if tag not in VOID: self.depth += 1

    def handle_endtag(self, tag):
        if self.depth and tag not in VOID: self.depth -= 1


def parsed(path):
    page = Page(); page.feed(path.read_text(encoding='utf-8')); return page


def main(site):
    site = Path(site).resolve(); source = Path('_data/handbook/stream.json')
    data = json.loads(source.read_text()); page_path = site / 'standards/stream/handbook/index.html'
    page = parsed(page_path); errors = []
    for section in data['sections']:
        if section['id'] not in page.ids: errors.append('Missing section anchor: ' + section['id'])
    expected_code = sum(1 for section in data['sections'] for block in section['blocks'] if block['type'] == 'code')
    if page.copy != expected_code: errors.append('Missing copy control for a code example')
    for href in page.links:
        url = urlsplit(href)
        if url.scheme or url.netloc: continue
        path = unquote(url.path)
        if path.startswith('/'):
            target = site / path.lstrip('/')
            if target.is_dir(): target /= 'index.html'
        elif path:
            target = (page_path.parent / path).resolve()
            if target.is_dir(): target /= 'index.html'
        else: target = page_path
        if not target.is_relative_to(site) or not target.is_file(): errors.append('Missing local destination: ' + href); continue
        if url.fragment and unquote(url.fragment) not in parsed(target).ids: errors.append('Missing anchor: ' + href)
    if errors: raise SystemExit('\n'.join(errors))
    print(f'Handbook rendered links, {len(data["sections"])} sections and {page.copy} copy controls: OK')


if __name__ == '__main__':
    if len(sys.argv) > 2: raise SystemExit('Usage: test_handbook_render.py [SITE_DIRECTORY]  (default: BABB_SITE, else _site)')
    main(sys.argv[1] if len(sys.argv) == 2 else os.environ.get('BABB_SITE', '_site'))
