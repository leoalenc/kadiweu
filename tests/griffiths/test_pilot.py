"""Pilot controls, scoring isolation and optional full-cohort integration."""
import json
import os
from pathlib import Path
import sys
import unittest
from copy import deepcopy
from collections import Counter

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src/griffiths'))
import pilot


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.items=pilot.cohort()
        self.key=self.items[0]['id']
        self.table={(10,3):('ºo','ǥo')}
        self.row=dict(source=dict(runs=[dict(page=10,span=3,start=0,end=2,text='ǥo')]),
                      lexical=dict(headword='ǥo',senses=[]))
        self.seg=dict(lines=[dict(page=10,runs=[dict(span=3,offsets=[0,2])])])
        self.expected=dict(characters=['ǥo'],boundaries=[[10,3,0,2]],fields=pilot.fields(self.row))
        shared=dict(baseline=pilot.BASE,manifest=pilot.sha(pilot.MANIFEST))
        self.bundle=dict(shared,items=[dict(x,positions=[[10,3,0,2]],proposal=self.expected)
                                      for x in self.items])
        self.review={k:dict(status='accepted',reviewer='Fixture',date='2026-12-26',
                            expected=deepcopy(v)) for k,v in self.expected.items()}
        self.ref=dict(shared,decisions={self.key:self.review})

    def result(self):
        return pilot.score(self.bundle,self.ref,self.table,{self.key:self.seg},{self.key:self.row})

    def test_unreviewed_is_not_gold(self):
        self.ref['decisions']={}
        r=self.result()
        self.assertIsNone(r['metrics']['all']['characters']['accuracy'])
        self.assertEqual(r['counts']['all']['fields.pending'],100)

    def test_field_error(self):
        self.row['lexical']['headword']='other'
        d=self.result()['details'][0]
        self.assertEqual(d['different_fields'],['headword'])
        self.assertEqual(d['results'],dict(characters='match',boundaries='match',fields='mismatch'))

    def test_character_error(self):
        self.table[10,3]=('ºo','oo')
        d=self.result()['details'][0]
        self.assertEqual(d['results'],dict(characters='mismatch',boundaries='match',fields='blocked'))

    def test_boundary_error(self):
        self.seg['lines'][0]['runs'][0]['offsets']=[0,1]
        d=self.result()['details'][0]
        self.assertEqual(d['results'],dict(characters='match',boundaries='mismatch',fields='blocked'))

    def test_corrections_and_deferral(self):
        self.review['fields'].update(status='corrected',note='test',expected=dict(headword='other',senses=[]))
        self.assertEqual(self.result()['counts']['all']['fields.mismatch'],1)
        self.review['fields'].update(status='deferred')
        self.assertEqual(self.result()['metrics']['all']['fields']['scored'],0)

    def test_reject_stale_or_inconsistent_reference(self):
        self.review['fields']['expected']['headword']='changed'
        with self.assertRaises(ValueError):
            self.result()
        self.ref['manifest']='stale'
        with self.assertRaises(ValueError):
            self.result()

    @unittest.skipUnless(os.getenv('GRIFFITHS_PILOT_RECORDS'),'Set GRIFFITHS_PILOT_RECORDS')
    def test_baseline_controls(self):
        path=Path(os.environ['GRIFFITHS_PILOT_RECORDS'])
        self.assertEqual(pilot.sha(path),pilot.BASE)
        rows=pilot.index(path)
        sample=[rows[x['id']] for x in self.items]
        self.assertEqual(len({p for x in sample for p in x['source']['pdf_pages']}),75)
        self.assertEqual(sum(len(x['source']['runs']) for x in sample),713)
        self.assertEqual(sum(bool(x['editorial']) for x in sample),8)
        self.assertEqual(sum(x['parse_status']=='partial' for x in sample),7)
        self.assertEqual(sum(len({r['column'] for r in x['source']['runs']})>1 for x in sample),2)
        idx={r['lexical']['headword']:r['lexical'] for r in sample}
        self.assertEqual(idx['nigotaǥa']['forms'][1]['gloss_pt'],'sua cidade')
        self.assertEqual(idx['niǥina']['forms'][-1]['usage_notes_pt'][0]['text'],'carinhoso')
        self.assertEqual(idx['-idele']['senses'][0]['numbering'],'implicit')
        self.assertEqual(idx['-gegi']['morphology']['plural_status'],'not_listed')
        self.assertEqual(idx['-awokoni']['morphology']['plural_status'],'explicitly_absent')
        self.assertEqual(len([r for r in sample if r['lexical']['headword']=='-acilo']),2)

    @unittest.skipUnless(os.getenv('GRIFFITHS_PILOT_REFERENCE'),'Set GRIFFITHS_PILOT_REFERENCE after review')
    def test_confirmed_reference(self):
        def env(name):
            return Path(os.environ['GRIFFITHS_'+name])
        bundle=json.loads(env('PILOT_PROPOSALS').read_bytes())
        reference=json.loads(env('PILOT_REFERENCE').read_bytes())
        pages={a[0] for item in bundle['items'] for a in item['positions']}
        report=pilot.score(bundle,reference,pilot.trace(env('REVIEWED'),pages),
                           pilot.index(env('SEGMENTS'),'griffiths-2002-'),pilot.index(env('PILOT_CURRENT')))
        for layer in pilot.LAYERS:
            self.assertEqual(report['counts']['all'][layer+'.match'],100,report['counts']['all'])
