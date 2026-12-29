import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'src/griffiths'))
import build_linked_v2 as v2


class Edition(unittest.TestCase):
    def test_preserve_printed_reference(self):
        rel = dict(runs=[3], source_text='-o(te)', target_id=None)
        data = {v2.OTOTA:dict(headword='otota', relations=[rel]),
                v2.PREFIX+'165-0215':dict(headword='-o(te)'),
                v2.PREFIX+'165-0088':dict(headword='-o(ta)')}
        self.assertEqual(v2.correction(data)['reading'], '-o(ta)')
        self.assertEqual(rel['source_text'], '-o(te)')
        self.assertIsNone(rel['target_id'])
        rel['source_text'] = 'ejote'
        with self.assertRaises(ValueError):
            v2.correction(data)

    def test_incomplete_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'validation.json'
            path.write_text('{}')
            p = subprocess.run([sys.executable, v2.__file__, '--build', '-o', tmp],
                               capture_output=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(b'Unexpected linked-v2 manifest', p.stderr)
            self.assertEqual(path.read_text(), '{}')
            self.assertEqual(list(Path(tmp).iterdir()), [path])

    @unittest.skipUnless(v2.OUT.exists(), 'Private linked-v2 unavailable')
    def test_reciprocal_links(self):
        report = v2.verify(v2.OUT)
        self.assertEqual((report['links'], report['without_either_link']), (4414, 185))
        def records(name):
            with (v2.OUT/name).open(encoding='utf8') as f:
                return {r['id']:r for r in map(json.loads, f)}
        back = records('backlinks.jsonl')
        pt = records('portuguese.jsonl')
        self.assertEqual(sum(len(b.get('editorial_links', [])) for b in back.values()), 2)
        for rule in v2.table(v2.RULES):
            group = pt[rule['id_pt']]['alignments'][int(rule['indice'])]
            self.assertIn(rule['id_origem'], [a['id'] for a in group['alvos']])
            edge, = group['editorial_targets']
            self.assertEqual(edge['id'], rule['id_destino'])
            inverse, = back[edge['id']]['editorial_links']
            self.assertEqual(inverse['id'], rule['id_pt'])
            self.assertEqual(inverse['alignment'], int(rule['indice']))
            self.assertEqual(inverse['relation'], rule['relacao'])
        self.assertTrue(any(len(a['alvos']) == 2 for r in pt.values()
                            if r['portuguese'] == 'babar' for a in r['alignments']))
