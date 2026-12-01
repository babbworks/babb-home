#!/usr/bin/env python3
"""Validate the source-linked Handbook content and source-change check."""
import copy
import importlib.util
import json
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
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
        data['hero_links'][0]['id'] = 'missing'
        data['sections'][1]['blocks'][1]['verification'] = 'tested'
        data['sections'][1]['blocks'][1].pop('verification_note', None)
        data['sections'][-1]['blocks'][0]['items'][0]['url'] = 'javascript:alert(1)'
        errors = handbook.validate(data)
        self.assertTrue(any('unique' in error for error in errors))
        self.assertTrue(any('route' in error for error in errors))
        self.assertTrue(any('hero link' in error for error in errors))
        self.assertTrue(any('tested code needs evidence' in error for error in errors))
        self.assertTrue(any('links must' in error for error in errors))

    def test_source_comparison_detects_uncommitted_changes(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            def git(*args): return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, text=True).stdout.strip()
            git('init', '-q'); git('config', 'user.name', 'Test'); git('config', 'user.email', 'test@example.invalid')
            (root / 'README.md').write_text('first\n'); git('add', 'README.md'); git('commit', '-qm', 'initial')
            data = {'source_revision': git('rev-parse', 'HEAD'), 'source_files': ['README.md']}
            data['sections'] = [{'id':'first', 'sources':[{'path':'README.md'}]}, {'id':'second', 'sources':[{'path':'README.md'}]}]
            self.assertEqual(handbook.source_changes(data, root), '')
            (root / 'README.md').write_text('changed\n')
            self.assertIn('README.md → first, second', handbook.source_changes(data, root))

    def test_source_comparison_reports_every_changed_source_and_missing_revision_file(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            def git(*args): return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, text=True).stdout.strip()
            git('init', '-q'); git('config', 'user.name', 'Test'); git('config', 'user.email', 'test@example.invalid')
            for file in ('a.md', 'b.md'): (root / file).write_text('original\n')
            git('add', 'a.md', 'b.md'); git('commit', '-qm', 'initial')
            data = {'source_revision':git('rev-parse', 'HEAD'), 'source_files':['a.md','b.md'], 'sections':[{'id':'a','sources':[{'path':'a.md'}]}, {'id':'b','sources':[{'path':'b.md'}]}]}
            (root / 'a.md').write_text('changed\n'); (root / 'b.md').write_text('changed\n')
            result = handbook.source_changes(data, root)
            self.assertIn('a.md → a', result); self.assertIn('b.md → b', result)
            data['source_files'].append('missing.md')
            with self.assertRaisesRegex(ValueError, 'Source missing'): handbook.source_changes(data, root)

    def test_link_checks_distinguish_missing_and_unverified(self):
        url = 'https://example.org/file'
        with patch.object(handbook, 'urlopen', side_effect=HTTPError(url, 404, 'not found', {}, None)):
            self.assertEqual(handbook.link_status(url)[0], 'broken')
        with patch.object(handbook, 'urlopen', side_effect=HTTPError(url, 403, 'forbidden', {}, None)):
            self.assertEqual(handbook.link_status(url)[0], 'unverified')
        with patch.object(handbook, 'urlopen', side_effect=URLError('offline')):
            self.assertEqual(handbook.link_status(url)[0], 'unverified')


if __name__ == '__main__': unittest.main()
