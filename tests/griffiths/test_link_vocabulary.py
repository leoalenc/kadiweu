import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'src/griffiths'))
import link_vocabulary as lv


class Links(unittest.TestCase):
    def test_proposal_and_two_targets(self):
        entry = dict(id='pt', equivalents=[dict(kbc='-v')])
        targets = [dict(id=k, ref='s1') for k in ('vi','vt')]
        for status in ('proposta', 'adjudicado'):
            d = dict(estado=status, classe='homógrafos', alvos=targets)
            g, = lv.align(entry, {}, {('pt',0):d})
            self.assertEqual((g['estado'],g['alvos']), (status,targets))

    def test_reject_conflict(self):
        e = dict(id='pt', equivalents=[dict(kbc='x'), dict(kbc='y')])
        def rule(group, key):
            return dict(estado='proposta', classe=group, alvos=[dict(id=key,ref=None)])
        with self.assertRaisesRegex(ValueError, 'Inconsistent'):
            lv.align(e, {}, {('pt',0):rule(lv.PAIR,'a'), ('pt',1):rule('expressão','b')})

    def test_integrity(self):
        e = dict(id='pt', equivalents=[dict(kbc='x', status='head_only', headword_ids=['a'])])
        linked = dict(e, alignments=lv.align(e, {'a':'x'}, {}))
        with self.assertRaisesRegex(ValueError,'Backlink'):
            lv.validate([e], [linked], [dict(id='a',links=[])], {'a':'x'})

    def test_snapshot(self):
        base = ROOT/'data/griffiths'
        f = base/'segmented/phase6/readings.jsonl'
        r = base/'reports/phase7/portuguese.jsonl'
        if not (f.is_file() and r.is_file()):
            self.skipTest('Private snapshots unavailable')
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)/'linked'
            cmd = [sys.executable, lv.__file__, str(f), str(r), '-o', str(dest)]
            subprocess.run(cmd, check=True, capture_output=True)
            stats = json.loads((dest/'validation.json').read_text(encoding='utf-8'))
            self.assertEqual(stats['review_rows'], {'proposta':109,'adjudicado':5})
            self.assertEqual(stats['by_status'], {'automático':4300,'proposta':108,'adjudicado':5})
            self.assertEqual((stats['raw_equivalents'],stats['readings'],stats['links']),
                             (4415,4413,4414))
            def read(name):
                return lv.missing.load(dest/name,stats['outputs'][name])
            pt = read('portuguese.jsonl')
            back = read('backlinks.jsonl')
            heads = {x['id']:x['lexical']['headword'] for x in lv.missing.load(f,lv.missing.FORWARD)}
            self.assertEqual(lv.validate(lv.missing.load(r,lv.missing.REVERSE),
                                         pt,back,heads),4414)
            def lookup(label):
                return [g for e in pt if e['portuguese']==label for g in e['alignments']]
            babar, = lookup('babar')
            self.assertEqual([a['id'][-8:] for a in babar['alvos']], ['030-0254','030-0265'])
            self.assertEqual(babar['estado'],'adjudicado')
            self.assertEqual([g['leitura'] for g in lookup('pessoa preguiçosa')],
                             ['abaciǥegi','nigojigo'])
            for phrase in ('ainda estava','almoço','dez'):
                g, = [x for x in lookup(phrase) if len(x['indices']) == 2]
                self.assertEqual(g['indices'],[0,1])
            self.assertEqual([g['leitura'] for g in lookup('ainda estava')],
                             ['eǥidaa diitigi','eǥidaa diiticogi'])
            self.assertEqual(lookup('finada')[0]['alvos'][0]['ref'],'r4')
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            for name, sha in stats['outputs'].items():
                self.assertEqual(lv.digest(dest/name), sha)
