#!/usr/bin/env python3
"""Validate the source-linked Handbook content and source-change check."""
import copy
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('handbook', ROOT / 'scripts/publishing/handbook.py')
handbook = importlib.util.module_from_spec(spec); spec.loader.exec_module(handbook)


class HandbookTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / '_data/handbook/stream.json').read_text())

    def test_real_handbook_is_valid_and_sources_are_named(self):
        self.assertEqual(handbook.validate(self.data), [])
        source = Path('/home/mp/make/stream')
        if source.is_dir():
            for name in self.data['source_files']:
                self.assertTrue((source / name).is_file(), name)

    def test_duplicate_sections_bad_routes_and_unsafe_links_are_refused(self):
        data = copy.deepcopy(self.data)
        data['sections'][1]['id'] = data['sections'][0]['id']
        data['routes'][0]['id'] = 'missing'
        data['sections'][-1]['blocks'][0]['items'][0]['url'] = 'javascript:alert(1)'
        errors = handbook.validate(data)
        self.assertTrue(any('unique' in error for error in errors))
        self.assertTrue(any('route' in error for error in errors))
        self.assertTrue(any('links must' in error for error in errors))

    def test_source_comparison_detects_uncommitted_changes(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            def git(*args): return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, text=True).stdout.strip()
            git('init', '-q'); git('config', 'user.name', 'Test'); git('config', 'user.email', 'test@example.invalid')
            (root / 'README.md').write_text('first\n'); git('add', 'README.md'); git('commit', '-qm', 'initial')
            data = {'source_revision': git('rev-parse', 'HEAD'), 'source_files': ['README.md']}
            self.assertEqual(handbook.source_changes(data, root), '')
            (root / 'README.md').write_text('changed\n')
            self.assertIn('README.md', handbook.source_changes(data, root))


if __name__ == '__main__': unittest.main()
