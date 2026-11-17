import unittest
from collections import Counter
from pathlib import Path
import json
from core.learning import lessons, cards, matches_answer

class CatalogueTargetTests(unittest.TestCase):
    def test_owned_counts_match_the_requested_targets(self):
        expected=json.loads((Path(__file__).resolve().parents[1] / 'data/pathway-targets.json').read_text())
        self.assertEqual({key: expected[key] for key in ('ai','junior','registered','offensive','redteam','exploit')},
                         {'ai':20,'junior':40,'registered':20,'offensive':15,'redteam':10,'exploit':10})
        content=lessons()
        self.assertEqual(Counter(x['path'] for x in content),Counter(expected))
        self.assertEqual({c['key']:c['count'] for c in cards({})},expected)
        self.assertEqual(len(content)*5,1395)

    def test_shared_evidence_does_not_complete_an_owned_pathway(self):
        records={'permissions':5}
        values={c['key']:c for c in cards(records)}
        self.assertGreater(values['security']['percent'],0)
        self.assertEqual(values['junior']['percent'],0)
        self.assertGreater(values['junior']['mapped_percent'],0)
        self.assertEqual(values['junior']['count'],40)

    def test_all_owned_lessons_map_to_their_path_and_have_changed_checks(self):
        content=lessons()
        for item in content:
            with self.subTest(concept=item['id']):
                self.assertIn(item['path'],item['tiers'])
                self.assertEqual(len({item['practice'],item['reinforce'],item['checkpoint']}),3)
                for stage in (3,4,5):
                    options=item.get('choices',{}).get(str(stage),[])
                    if options:
                        self.assertEqual(sum(matches_answer(item,stage,o['value']) for o in options),1)
                        self.assertTrue(all(o['label'].strip() for o in options))

    def test_every_pathway_completes_only_its_own_bar(self):
        for path in {item['path'] for item in lessons()}:
            records={item['id']:5 for item in lessons() if item['path']==path}
            card=next(c for c in cards(records) if c['key']==path)
            self.assertEqual(card['percent'],100)
