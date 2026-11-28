#!/usr/bin/env python3
"""Checks for source provenance and explicit note relationships."""
import hashlib
import importlib.util
import unittest
from pathlib import Path


def module(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + '.py'))
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result


telegraph = module('telegraph')
relations = module('relations')


class SourceTests(unittest.TestCase):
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
