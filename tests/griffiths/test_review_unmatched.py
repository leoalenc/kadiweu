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
        self.assertEqual(sum(r['estado'] == 'em aberto' for r in rows), 8)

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
