"""Phase 4 fixtures and optional whole-section tests."""
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src/griffiths"))
from parse_entries import parse
from validate_entries import audit, check, validator


def fixture():
    runs=[]
    for i,(word,role) in enumerate([("-idele","head"),("vi","label"),("brigar","gloss"),
                                     ("2","sense_number"),("combater","gloss")]):
        runs.append(dict(span=251+i,text=word,role=role,offsets=[0,len(word)],
                         font="Fixture",size=12,italic=i==1,bold=i!=1))
    return dict(id="kbc-073-0251",headword="-idele",
                lines=[dict(page=73,column=2,tags=[],runs=runs)],
                review=dict(status="adjudicated",decision="source_numbering_irregularity",
                            reviewer="Fixture",date="2026-12-25"))


class SchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema=validator()

    def test_numbering_and_analysis(self):
        e=fixture()
        r=parse(e)
        self.assertEqual([s["numbering"] for s in r["lexical"]["senses"]],["implicit","explicit"])
        self.assertIsNone(r["lexical"]["senses"][0]["marker"])
        r["analysis"].append(dict(status="proposed",author="tester",statement="test",evidence="fixture"))
        check(r,self.schema,e)

    def test_unknown_material(self):
        e=fixture()
        e["lines"][0]["runs"][-1]["role"]="unknown"
        r=parse(e)
        self.assertEqual(r["parse_status"],"partial")
        self.assertEqual(r["source"]["runs"][-1]["text"],"combater")
        check(r,self.schema,e)

    def test_reject_invalid_records(self):
        e=fixture()
        original=parse(e)
        for path,value in [
                (("id",),"wrong"),(("source","pdf_pages"),[72]),
                (("source","runs",2,"text"),"alterado"),
                (("lexical","senses",0,"marker"),0),
                (("lexical","senses",0,"gloss_pt"),"fight"),
                (("lexical","senses",1,"runs"),[99]),
                (("lexical","labels",0,"run"),42),
                (("lexical","upos"),"VERB"),(("parse_status",),"partial")]:
            with self.subTest(path=path):
                r=deepcopy(original)
                obj=r
                for key in path[:-1]:
                    obj=obj[key]
                obj[path[-1]]=value
                with self.assertRaises(ValueError):
                    check(r,self.schema,e)

    def test_identity_and_alignment(self):
        line=json.dumps(parse(fixture()))
        for lines,source in [([line,line],None),([line],[]),([],None)]:
            with self.assertRaises(ValueError):
                audit(lines,source)

    @unittest.skipUnless(os.getenv("GRIFFITHS_SEGMENTS"),"Set GRIFFITHS_SEGMENTS")
    def test_all_entries(self):
        segments=Path(os.environ["GRIFFITHS_SEGMENTS"]).read_bytes().splitlines()
        rows=[parse(json.loads(x)) for x in segments]
        report=audit((json.dumps(x) for x in rows),segments)
        self.assertEqual(report["entries"],3720)
        self.assertEqual(report["counts"]["partial"],19)
        self.assertEqual(sum(r["segmentation_review"] is not None for r in rows),16)
        self.assertEqual(sum(r["lexical"]["headword"]=="-acilo" for r in rows),2)
        idx={r["lexical"]["headword"]:r["lexical"] for r in rows}
        self.assertEqual(idx["anicina"]["labels"],[])
        self.assertEqual([x["gloss_pt"] for x in idx["epoagi"]["senses"]],["porta","porteira"])
        self.assertEqual(idx["xaanto"]["senses"][0]["gloss_pt"],"santo imagem ou ídolo")
        self.assertEqual(idx["loxooxegi"]["senses"][0]["explanations_pt"],["caçula"])
        self.assertEqual(idx["nigotaǥa"]["examples"][0]["pt"],"sua cidade")
        self.assertEqual(idx["-boonaǥadi"]["forms"][0]["text"],"-boonaǥatedi")
        self.assertEqual(idx["-idele"]["senses"][0]["numbering"],"implicit")
        self.assertEqual(report['counts']['nouns'], 1825)
        self.assertEqual([report['counts']['noun_header_%s' % i] for i in range(3)],
                         [375, 1334, 116])
        self.assertEqual(report['counts']['translated_forms'], 2890)
        self.assertEqual((report['counts']['noun_ger'],report['counts']['other_ger']), (67,5))
        self.assertEqual(report['counts']['later_candidates'],14)
        self.assertTrue(idx['niwai']['morphology']['is_noun'])
        self.assertIsNone(idx['naǥana']['morphology'])
        self.assertIn('plural_scope',idx['libiwe']['morphology']['review'])
        self.assertEqual(idx['nikoxeedi']['morphology']['later_candidates'][0]['text'],'nikojetedi')
        self.assertEqual(idx['limeedi']['morphology']['plurals'][1]['marker_runs'],[3,4])
        self.assertEqual(idx['aniatagigi']['morphology']['plurals'][0]['marker'],'(ger)')
        self.assertEqual(idx['laxokodi']['morphology']['plural_status'],'plural_form')
        self.assertEqual(idx['diigite']['morphology']['plural_status'],'plural_only')
        self.assertEqual(idx['nigotaǥa']['relations'][0]['target_id'],'griffiths-2002-kbc-140-0192')
        self.assertEqual(idx['-gegi']['forms'][0]['kind'],'possible_possessed')
        self.assertTrue(report['link_candidates'])


def nominal_fixture(head, words, label='subst masc', note=None):
    e=fixture()
    e.update(headword=head,review=None)
    runs=e['lines'][0]['runs']
    runs.clear()
    pairs=[(head,'head')]+[(w,'note' if w.startswith('(') else 'form') for w in words]
    pairs.extend([(label,'label'),('teste','gloss')])
    if note:
        pairs.append((note,'note'))
    for i,(word,role) in enumerate(pairs):
        runs.append(dict(span=251+i,text=word,role=role,offsets=[0,len(word)],
                         font='Fixture',size=12,italic=role=='label',bold=role=='form'))
    return e


class NominalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema=validator()

    def project(self,*args,**kwargs):
        e=nominal_fixture(*args,**kwargs)
        r=parse(e)
        check(r,self.schema,e)
        return r['lexical']['morphology']

    def test_one_and_two(self):
        for head,words in [('nigotaǥa',['nigotadi']),('liwenigi',['liwenadi','liwenaǥa'])]:
            m=self.project(head,words)
            self.assertEqual([g['forms'] for g in m['plurals']],[[w] for w in words])
            self.assertEqual(m['plural_status'],'documented')

    def test_missing_and_absent(self):
        self.assertEqual(self.project('-gegi',[])['plural_status'],'not_listed')
        m=self.project('-awokoni',[],note='(não tem forma plural)')
        self.assertEqual(m['plural_status'],'explicitly_absent')
        self.assertEqual(m['status_runs'],[3])

    def test_general_and_variants(self):
        m=self.project('abaciǥegi',['abaciǥaǥa','abaciǥegipi','(ger)'])
        self.assertEqual([g['marker'] for g in m['plurals']],[None,'(ger)'])
        m=self.project('lakapetegi',['lakapetedi','lakapetedipi/lakapetegipi','(ger)'])
        self.assertEqual(m['plurals'][1]['forms'],['lakapetedipi','lakapetegipi'])
        self.assertIn('slash_scope',m['review'])
        m=self.project('etaloma',['etalomali, etalomigoli'])
        self.assertEqual([g['forms'] for g in m['plurals']],[['etalomali'],['etalomigoli']])

    def test_split_marker_and_label(self):
        e=nominal_fixture('abaciǥegi',['abaciǥaǥa','abaciǥegipi','(ger',')'])
        line=e['lines'][0]
        e['lines'].append(dict(line,runs=line['runs'][4:]))
        del line['runs'][4:]
        r=parse(e)
        check(r,self.schema,e)
        g=r['lexical']['morphology']['plurals'][1]
        self.assertEqual(g['marker_runs'],[3,4])
        g['marker_runs']=[3]
        with self.assertRaises(ValueError):
            check(r,self.schema)
        self.assertTrue(self.project('niwai',['niwailidi'],'núm, loc, subst masc')['is_noun'])
        self.assertIsNone(self.project('naǥana',['niǥinoa'],'dem fem'))

    def test_possession_and_link(self):
        e=nominal_fixture('nigotaǥa',['nigotadi'],'subst fem')
        e['id']='kbc-140-0164'
        line=e['lines'][0]
        line['page']=140
        for j,r in enumerate(line['runs']):
            r['span']=164+j
        for kbc,pt in [('ǥanigotaǥa','sua cidade'),('nigotakawaana','aldeia')]:
            pair=[]
            for word,role in [(kbc,'related_form'),(pt,'translation_candidate')]:
                pair.append(dict(line['runs'][0],text=word,role=role,offsets=[0,len(word)],
                                 span=164+sum(len(x['runs']) for x in e['lines'])+len(pair)))
            e['lines'].append(dict(line,runs=pair))
        r=parse(e)
        check(r,self.schema,e)
        lex=r['lexical']
        self.assertEqual([(f['kind'],f['gloss_pt']) for f in lex['forms'][1:]],
                         [('possessed','sua cidade'),('related_lexeme','aldeia')])
        self.assertEqual(len(lex['relations']),1)
        lex['forms'][1]['gloss_pt']='aldeia'
        with self.assertRaises(ValueError):
            check(r,self.schema)
