#!/usr/bin/env python3
"""Check that every Stream visual has a usable page and its expected asset."""
import json
import re
import unittest
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]


class StreamVisualsTest(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((ROOT / '_data/stream_visuals.json').read_text())

    def test_every_visual_has_unique_page_and_asset(self):
        self.assertEqual(len(self.rows), 17)
        self.assertEqual(len({row['id'] for row in self.rows}), len(self.rows))
        self.assertEqual(sum(row['section'] == 'labs' for row in self.rows), 4)
        for row in self.rows:
            with self.subTest(visual=row['id']):
                page = ROOT / 'standards/stream' / row['section'] / row['id'] / 'index.html'
                self.assertIn('visual_id: ' + row['id'], page.read_text())
                self.assertIn('catalog_section: ' + row['section'], page.read_text())
                self.assertTrue((ROOT / 'assets/stream-visuals' / row['file']).is_file())
                if row['section'] == 'labs':
                    legacy = ROOT / 'standards/stream/visuals' / row['id'] / 'index.html'
                    self.assertIn('/standards/stream/labs/' + row['id'] + '/', legacy.read_text())
                    self.assertIn('http-equiv="refresh"', legacy.read_text())
        self.assertTrue((ROOT / 'assets/mermaid/mermaid.min.js').is_file())
        self.assertTrue((ROOT / 'assets/mermaid/LICENSE').is_file())

    def test_canvas_mockups_have_complete_rendered_content(self):
        base = ROOT / 'assets/stream-visuals/embeds'
        now = BeautifulSoup((base / 'now-agent-operator.html').read_text(), 'html.parser')
        acts = BeautifulSoup((base / 'the-64-acts.html').read_text(), 'html.parser')
        for soup in (now, acts):
            self.assertFalse(soup.find_all(['sc-for', 'sc-if']))
            self.assertNotIn('{{', str(soup))
        self.assertEqual(len(now.select('tbody tr')), 4)
        codes = re.findall(r'\b0x[0-3][0-9A-F]\b', acts.get_text(' '))
        self.assertGreaterEqual(len(set(codes)), 64)
        self.assertIn('Model call m2', now.get_text(' '))


if __name__ == '__main__': unittest.main()
