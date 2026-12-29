import csv
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src/griffiths'))
from review_candidates import DECISIONS, describe, review, load, FORWARD, REVERSE


class CandidateTests(unittest.TestCase):
    def setUp(self):
        with DECISIONS.open(encoding='utf-8') as f:
            self.rows = list(csv.DictReader(f, delimiter='\t'))

    def test_inventory(self):
        self.assertEqual(len(self.rows), 49)
        self.assertEqual(len({(r['id_pt'], r['indice']) for r in self.rows}), 49)
        self.assertEqual(Counter(r['estado'] for r in self.rows),
                         {'proposta': 48, 'adjudicado': 1})
        decision, = [r for r in self.rows if r['estado'] == 'adjudicado']
        self.assertEqual(decision['alvos'].split(','),
                         ['griffiths-2002-kbc-030-0254', 'griffiths-2002-kbc-030-0265'])

    def test_reference(self):
        entry = dict(lexical=dict(headword='x, y', labels=[], forms=[],
                                  senses=[dict(gloss_pt='z', explanations_pt=[])]))
        self.assertIn('z', describe(entry, 's1', 'y', 'variante'))
        for ref, text in [('s0', 'y'), ('r1', 'y'), ('s1', 'a')]:
            with self.assertRaises(ValueError):
                describe(entry, ref, text, 'variante')

    def test_coverage(self):
        r = dict(id='a', equivalents=[dict(status='form_only')])
        with self.assertRaises(ValueError):
            list(review([], [r], []))

    def test_snapshot(self):
        root = Path(__file__).resolve().parents[2] / 'data/griffiths'
        f = root / 'segmented/phase6/readings.jsonl'
        r = root / 'reports/phase7/portuguese.jsonl'
        if not (f.is_file() and r.is_file()):
            self.skipTest('Private snapshots unavailable')
        rows = list(review(load(f, FORWARD), load(r, REVERSE), self.rows))
        self.assertEqual(Counter(x['tipo'] for x in rows),
                         {'multiple_heads': 34, 'multiple_forms': 3, 'form_only': 12})
        row, = [x for x in rows if x['estado'] == 'adjudicado']
        self.assertEqual((row['portugues'], row['kbc']), ('babar', '-awale'))
        self.assertEqual(row['referencias'], 's1,s1')
        self.assertEqual(row['comparacao'].split(' | '), [
            '-awale vt [s1] babar / deixando saliva cair',
            '-awale vi [s1] babar',
        ])
