import csv
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'src/griffiths'))
import audit_unlinked as au


class Unlinked(unittest.TestCase):
    def test_table(self):
        with au.RESOURCE.open(encoding='utf-8') as stream:
            rows = list(csv.DictReader(stream, delimiter='\t'))
        self.assertEqual(len(rows), 187)
        self.assertEqual(len({r['id'] for r in rows}), 187)
        self.assertEqual(sum(r['acao']=='decisão editorial' for r in rows), 2)

    def test_orthography(self):
        self.assertNotEqual(au.key('ǥotamoǥo'), au.key('gotamoǥo'))
        self.assertNotEqual(au.key('ǥapiiloǥo'), au.key('ǥapiloǥo'))
        self.assertNotEqual(au.key('-igo'), au.key('igo'))

    def test_reject_incomplete_or_repeated(self):
        for d in ([], [{'id':'a'}]*2):
            with self.assertRaisesRegex(ValueError, 'decisions'):
                list(au.audit([dict(id='a')], [], [dict(id='a', links=[])], d))

    def test_snapshot(self):
        base = ROOT/'data/griffiths'
        edition = base/'reports/consultation/linked-v1'
        f = base/'segmented/phase6/readings.jsonl'
        if not f.exists() or not edition.exists():
            self.skipTest('Private linked-v1 unavailable')
        rows = au.generate(f, edition)
        self.assertEqual(len(rows),187)
        self.assertEqual(sum(bool(r['candidato_original']) for r in rows),69)
        self.assertEqual({r['equivalente_literal'] for r in rows},{'não'})
        self.assertEqual({r['lema'] for r in rows if r['acao']=='decisão editorial'},
                         {'ǥapiiloǥo','ǥotamoǥo'})

        fish, = [r for r in rows if r['relacao']=='associação provisória']
        self.assertEqual((fish['forma_impressa'],fish['ref_origem'],fish['lema']),
                         ('ǥapiloǥo','r5','ǥapiiloǥo'))
        cotton, = [r for r in rows if r['relacao']=='possível variante de']
        self.assertEqual((cotton['forma_impressa'],cotton['lema'],cotton['plural_destino']),
                         ('gotamoǥo','ǥotamoǥo','ǥotamokijadi'))
