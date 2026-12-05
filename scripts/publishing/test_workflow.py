#!/usr/bin/env python3
"""Checks for source provenance and explicit note relationships."""
import contextlib
import hashlib
import importlib.util
import io
import unittest
from unittest import mock
from pathlib import Path


def module(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + '.py'))
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result


telegraph = module('telegraph')
relations = module('relations')


class SourceTests(unittest.TestCase):
    def test_all_catalogue_sections_can_be_selected(self):
        self.assertEqual(set(telegraph.SECTIONS), set(telegraph.CATALOGUE))
        self.assertEqual(telegraph.notes_url('workwarrior'), 'https://www.babb.tel/workwarrior/field-notes/')
        self.assertEqual(telegraph.notes_url('workpads-standard'), 'https://www.babb.tel/notes/')
        for section in telegraph.SECTIONS:
            telegraph.validate_queue_row({'id':'example', 'status':'queued', 'section':section})
        with self.assertRaises(ValueError):
            telegraph.validate_queue_row({'id':'example', 'status':'queued', 'section':'nonexistent'})

    def test_new_section_index_preflight_does_not_create_remote_page(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / 'index.json').write_text('{}')
            with mock.patch.object(telegraph, 'DATA', path), mock.patch.object(telegraph, 'api') as api:
                telegraph.update_index({'section':'workwarrior'}, check_only=True)
                api.assert_not_called()

    def test_multiple_sources_are_distinct_and_all_rendered(self):
        sources = [{'repository':'babbworks/stream', 'path':f'docs/{n}.md', 'revision':'abc',
                    'url':f'https://example.org/{n}', 'sha256':'a'*64} for n in (1, 2)]
        self.assertEqual(telegraph.validate_sources(sources), sources)
        self.assertEqual([n['children'][0]['attrs']['href'] for n in telegraph.source_nodes(sources)],
                         ['https://example.org/1', 'https://example.org/2'])
        with self.assertRaises(ValueError): telegraph.validate_sources(sources + sources[:1])
        with self.assertRaises(ValueError): telegraph.validate_sources([{**sources[0], 'url':'javascript:bad'}])

    def test_relative_source_links_resolve_to_source_revision(self):
        nodes = telegraph.nodes('# A\n\n[Next](02-next.md)', 'https://github.com/x/y/blob/abc/docs/01.md')
        self.assertEqual(nodes[0]['children'][0]['attrs']['href'], 'https://github.com/x/y/blob/abc/docs/02-next.md')


class NativeRowTests(unittest.TestCase):
    """Notes that live on the site have no Telegraph page to fetch or index."""
    rows = [{'id':'bn-a', 'status':'live', 'section':'stream', 'source':'native', 'title':'On site',
             'date':'2026-12-01', 'local_url':'/standards/stream/notes/on-site/'},
            {'id':'bn-b', 'status':'live', 'section':'stream', 'title':'Remote', 'date':'2026-11-01',
             'category':'making', 'excerpt':'x', 'telegraph_url':'https://telegra.ph/x', 'telegraph_path':'x'}]

    def test_the_telegraph_index_leaves_native_notes_out(self):
        text = str(telegraph.index_nodes(self.rows, 'stream'))
        self.assertIn('Remote', text)
        self.assertNotIn('On site', text)

    def test_refreshing_snapshots_skips_native_notes(self):
        taken = []
        with mock.patch.object(telegraph, 'register', return_value=[dict(r) for r in self.rows]), \
             mock.patch.object(telegraph, 'snapshot', side_effect=lambda row: taken.append(row['id'])), \
             mock.patch.object(telegraph, 'save'), mock.patch('sys.argv', ['telegraph.py', 'snapshot']), \
             contextlib.redirect_stdout(io.StringIO()):
            telegraph.main()
        self.assertEqual(taken, ['bn-b'])

    def test_a_native_note_cannot_be_edited_on_telegraph(self):
        with mock.patch.object(telegraph, 'register', return_value=[dict(r) for r in self.rows]), \
             mock.patch('sys.argv', ['telegraph.py', 'edit', 'bn-a', 'draft.md']):
            with self.assertRaisesRegex(SystemExit, 'lives on the site'):
                telegraph.main()


class RelationTests(unittest.TestCase):
    def test_directed_evidenced_relation_validation(self):
        posts = [{'id':'a','status':'live','section':'stream'}, {'id':'b','status':'live','section':'stream'},
                 {'id':'c','status':'live','section':'outstack'}]
        def relation(target='b', url='https://example.org/evidence'):
            key = ('a', 'responds-to', target)
            return {'id':'rel-'+hashlib.sha256('\0'.join(key).encode()).hexdigest()[:12], 'from':'a', 'type':'responds-to', 'to':target, 'evidence':{'url':url, 'note':'Names the earlier note.'}}
        good = relation(); relations.validate([good], posts)
        for invalid in ([good, good], [relation('a')], [relation('c')], [relation(url='http://example.org')]):
            with self.assertRaises(ValueError): relations.validate(invalid, posts)


if __name__ == '__main__': unittest.main()
