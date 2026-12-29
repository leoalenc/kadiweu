import csv
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src/griffiths'))
from review_unmatched import TABLE, review


class Review(unittest.TestCase):
    def test_inventory(self):
        with TABLE.open(encoding='utf-8') as f:
            rows = list(csv.DictReader(f, delimiter='\t'))
        self.assertEqual(len(rows), 65)
        self.assertEqual(len({(r['id_pt'], r['indice']) for r in rows}), 65)
        self.assertEqual(sum(r['estado'] == 'em aberto' for r in rows), 0)
        self.assertEqual(sum(r['estado'] == 'proposta' for r in rows), 61)
        by_key = {(r['id_pt'], r['indice']): r for r in rows}
        for pt, index, target in [('178-0031', '0', '173-0058'),
                                  ('179-0161', '1', '093-0185'),
                                  ('196-0093', '1', '133-0013')]:
            row = by_key[('griffiths-2002-pt-' + pt + '-0', index)]
            self.assertEqual(row['estado'], 'adjudicado')
            self.assertEqual(row['comparar'], 'griffiths-2002-kbc-' + target)
        deer = by_key[('griffiths-2002-pt-237-0204-0', '1')]
        self.assertEqual(deer['estado'], 'adjudicado')
        self.assertEqual(deer['comparar'], 'griffiths-2002-kbc-061-0151')
        self.assertIn('abanar', by_key[('griffiths-2002-pt-178-0031-0', '0')]['nota'])

    def test_possession(self):
        with TABLE.open(encoding='utf-8') as f:
            rows = list(csv.DictReader(f, delimiter='\t'))
        actual = {(r['id_pt'], r['indice']): (r['comparar'], r['estado'])
                  for r in rows if r['classe'] == 'flexão possessiva'}
        expected = {
            ('194-0117', '0'): '034-0205',
            ('212-0119', '1'): '034-0205',
            ('212-0221', '0'): '018-0077',
            ('223-0164', '0'): '022-0038',
        }
        self.assertEqual(actual, {
            ('griffiths-2002-pt-' + key + '-0', index):
            ('griffiths-2002-kbc-' + target, 'proposta')
            for (key, index), target in expected.items()
        })

    def test_wrap(self):
        f = dict(id='a', lexical=dict(headword='x  y', senses=[]), source=dict(pdf_pages=[1]))
        q = dict(kbc='x', line=0, candidates=[])
        r = dict(id='b', portuguese='z', lines=[dict(page=2), dict(page=2)],
                 equivalents=[q, dict(kbc='y', line=1, candidates=['a'])])
        d = dict(indice='0', id_pt='b', comparar='a', classe='quebra de linha', estado='proposta')
        self.assertEqual(list(review([f], [r], [d]))[0]['seguinte'], 'y')
        self.assertEqual(q['kbc'], 'x')
        with self.assertRaises(ValueError):
            list(review([f], [r], []))
        with self.assertRaises(KeyError):
            list(review([f], [r], [d, d]))
        q['kbc'] = 'w'
        with self.assertRaises(ValueError):
            list(review([f], [r], [d]))
