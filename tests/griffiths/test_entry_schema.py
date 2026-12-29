"""Phase 4 fixtures and optional whole-section tests."""
from collections import Counter
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src/griffiths"))
from parse_entries import parse
from lexical_adjudications import DECISIONS
from validate_entries import audit, check, validator


def occurrences(rows):
    """Compare each subordinate Portuguese span once, including moved links."""
    result = Counter()
    for row in rows:
        for form in row['lexical']['forms']:
            if 'gloss_pt' in form:
                result[row['id'],form['run'],tuple(form['gloss_runs']),form['gloss_pt']] += 1
            for note in form.get('usage_notes_pt',[]):
                result[row['id'],form['run'],tuple(note['runs']),note['text']] += 1
        for rel in row['lexical']['relations']:
            if 'source_entry_id' in rel:
                result[rel['source_entry_id'],rel['runs'][0],tuple(rel['runs'][1:]),rel['gloss_pt']] += 1
    return result


def fixture():
    runs=[]
    for i,(word,role) in enumerate([("-idele","head"),("vi","label"),("brigar","gloss"),
                                     ("2","sense_number"),("combater","gloss")]):
        runs.append(dict(span=250+i,text=word,role=role,offsets=[0,len(word)],
                         font="Fixture",size=12,italic=i==1,bold=i!=1))
    return dict(id="kbc-073-0250",headword="-idele",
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
        if os.environ.get('GRIFFITHS_BASELINE'):
            with open(os.environ['GRIFFITHS_BASELINE'],encoding='utf8') as stream:
                baseline = [json.loads(line) for line in stream]
            self.assertEqual(len(baseline),len(rows))
            for old,new in zip(baseline,rows):
                self.assertEqual(old['schema_version'],'1.1.0')
                for key in ('id','source','segmentation_review','unresolved'):
                    self.assertEqual(old[key],new[key])
                if not new['editorial']:
                    expected = dict(old['lexical'], explanations_pt=[])
                    if new['id'] == 'griffiths-2002-kbc-027-0123':
                        expected.update(headword='apakanigo',
                                        forms=[dict(text='apakaxedi', run=0, kind='plural')])
                    self.assertEqual(expected, new['lexical'])
            self.assertEqual(occurrences(baseline),occurrences(rows))
        for row in rows:
            lex = row['lexical']
            if (lex['morphology'] or {}).get('is_noun'):
                self.assertEqual(lex['headword'], lex['morphology']['headword'])
        self.assertEqual(report["entries"],3720)
        self.assertEqual(report["counts"]["partial"],19)
        self.assertEqual(sum(r["segmentation_review"] is not None for r in rows),16)
        self.assertEqual(sum(r["lexical"]["headword"]=="-acilo" for r in rows),2)
        idx={r["lexical"]["headword"]:r["lexical"] for r in rows}
        self.assertEqual(idx["anicina"]["labels"],[])
        self.assertEqual([x["gloss_pt"] for x in idx["epoagi"]["senses"]],["porta","porteira"])
        self.assertEqual(idx["xaanto"]["senses"][0]["gloss_pt"],"santo imagem ou ídolo")
        self.assertEqual(idx["loxooxegi"]["senses"][0]["explanations_pt"],["caçula"])
        self.assertEqual(idx["nigotaǥa"]["forms"][1]["gloss_pt"],"sua cidade")
        self.assertEqual(idx["-boonaǥadi"]["forms"][0]["text"],"-boonaǥatedi")
        self.assertEqual(idx["-idele"]["senses"][0]["numbering"],"implicit")
        self.assertEqual(report['counts']['nouns'], 1825)
        self.assertEqual([report['counts']['noun_header_%s' % i] for i in range(3)],
                         [375, 1334, 116])
        self.assertEqual(report['counts']['translated_forms'], 2889)
        self.assertEqual(report['counts']['candidate_translations'], 2883)
        self.assertEqual(report['counts']['confirmed_translations'], 6)
        self.assertEqual(report['counts']['usage_notes'], 1)
        self.assertEqual({r['id'] for r in rows if r['editorial']},set(DECISIONS))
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
        runs.append(dict(span=250+i,text=word,role=role,offsets=[0,len(word)],
                         font='Fixture',size=12,italic=role=='label',bold=role=='form'))
    return e


class NominalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema=validator()

    def test_shared_nominal_span(self):
        entry = nominal_fixture('apakanigo apakaxedi', [])
        entry['id'] = 'kbc-027-0123'
        line = entry['lines'][0]
        line['page'] = 27
        line['runs'][0]['span'] = 123
        line['runs'][2]['text'] = 'ema'
        line['runs'][2]['offsets'] = [0,3]
        original = deepcopy(entry)
        for mode in (None, 'rules', 'readings'):
            row = parse(entry, mode)
            check(row, self.schema, entry)
            self.assertEqual(entry, original)
            self.assertEqual(row['source']['runs'][0]['text'], 'apakanigo apakaxedi')
            lex = row['lexical']
            self.assertEqual(lex['headword'], 'apakanigo')
            self.assertEqual(lex['forms'], [dict(text='apakaxedi', run=0, kind='plural')])
            self.assertEqual(lex['senses'][0]['gloss_pt'], 'ema')
        for key, value in [('headword', 'apakanigo apakaxedi'), ('forms', [])]:
            row = parse(entry)
            row['lexical'][key] = value
            with self.assertRaises(ValueError):
                check(row, self.schema)

    def test_multiword_control(self):
        for head in ('duas palavras', 'apakanigo apakaxedi'):
            lex = parse(nominal_fixture(head, []))['lexical']
            self.assertEqual(lex['headword'], head)
            self.assertEqual(lex['forms'], [])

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
        e=review_fixture('140-0164')
        r=parse(e)
        check(r,self.schema,e)
        lex=r['lexical']
        self.assertFalse(lex['examples'])
        self.assertEqual([(f['kind'],f['gloss_pt']) for f in lex['forms'][1:]],
                         [('possessed','sua cidade'),('related_lexeme','aldeia')])
        self.assertEqual(len(lex['relations']),1)
        lex['forms'][1]['gloss_pt']='aldeia'
        with self.assertRaises(ValueError):
            check(r,self.schema)


# Line breaks and roles for the reviewed entries. Use the exact source strings
# from the resource so that these tests also run without the dictionary PDF.
LAYOUT = {
    '012-0037':'hlg e', '012-0045':'hfllngng e e rt', '012-0065':'hlg rt',
    '073-0251':'hlgngng rt', '126-0036':'hflg ra e ra',
    '140-0164':'hflg rt rt', '140-0192':'hf lg rt', '141-0162':'hflg ra e e rt rat',
}


def review_fixture(suffix):
    key='kbc-'+suffix
    page,span=map(int,suffix.split('-'))
    words=DECISIONS['griffiths-2002-'+key]['expected_runs']
    roles=dict(h='head',f='form',l='label',g='gloss',n='sense_number',e='explanation',
               r='related_form',t='translation_candidate',a='note')
    lines=[]
    i=0
    for codes in LAYOUT[suffix].split():
        runs=[]
        for code in codes:
            word=words[i]
            runs.append(dict(text=word,role=roles[code],span=span+i,offsets=[0,len(word)],
                             font='Fixture',size=12,bold=code in 'hfr',italic=code in 'la'))
            i+=1
        lines.append(dict(page=page,column=1,tags=[],runs=runs))
    return dict(id=key,headword=words[0],lines=lines,
                review=fixture()['review'] if suffix=='073-0251' else None)


class AdjudicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema=validator()

    def record(self,suffix):
        entry=review_fixture(suffix)
        row=parse(entry)
        check(row,self.schema,entry)
        check(row,self.schema)
        return row

    def test_explanation_and_scope(self):
        row=self.record('012-0045')
        lex=row['lexical']
        self.assertEqual(lex['explanations_pt'][0]['runs'],[8,9])
        self.assertEqual([s['explanations_pt'] for s in lex['senses']],[[],[]])
        self.assertEqual([x['text'] for x in row['editorial'][0]['interpretation']],
                         ['cabeça de pessoa','capitão, chefe de festa ou qualquer líder'])
        self.assertFalse(lex['relations'])
        self.assertFalse(lex['examples'])
        self.assertEqual(row['source']['runs'][10]['text'],'-acilotidi')
        self.assertEqual(self.record('012-0037')['lexical']['senses'][0]['explanations_pt'],
                         ['somente quando a pele está cortada'])

    def test_reassigned_and_reciprocal(self):
        verb,noun,target=[self.record(k) for k in ('012-0037','012-0045','012-0065')]
        link=verb['lexical']['relations'][0]
        self.assertEqual((link['source_entry_id'],link['runs'],link['target_id'],link['gloss_pt']),
                         (noun['id'],[10,11],target['id'],'ferir'))
        back=target['lexical']['relations'][0]
        self.assertEqual(back['target_id'],verb['id'])
        with self.assertRaises(ValueError):
            audit(map(json.dumps,[verb,target]))
        back['target_id']=noun['id']
        with self.assertRaises(ValueError):
            check(target,self.schema)
        link['runs']=[0,1]
        with self.assertRaises(ValueError):
            check(verb,self.schema)

    def test_applicative(self):
        row=self.record('073-0251')
        f=row['lexical']['forms'][0]
        self.assertEqual((f['kind'],f['gloss_pt']),('transitive_form','brigar com, lutar com'))
        self.assertEqual(f['evidence']['pdf_page'],286)
        self.assertEqual(row['analysis'][0]['suffix'],'-ǥe')
        self.assertEqual(row['analysis'][0]['ud'],{'Voice':'Appl','applied_argument':'obj:appl'})
        row['analysis'][0]['ud']['applied_argument']='iobj:appl'
        with self.assertRaises(ValueError):
            check(row,self.schema)

    def test_demonstrative_pair(self):
        fem,masc=self.record('126-0036'),self.record('141-0162')
        for r,other,dim in [(fem,masc,'naǥanoda'),(masc,fem,'niǥinoda')]:
            lex=r['lexical']
            plural,counterpart=lex['forms'][:2]
            self.assertEqual((plural['text'],plural['kind']),('niǥinoa','plural'))
            self.assertEqual(counterpart['target_id'],other['id'])
            self.assertEqual(counterpart['gender'],other['lexical']['gender'])
            self.assertEqual(lex['forms'][-1]['text'],dim)
            self.assertEqual(lex['forms'][-1]['annotation_pt']['text'],'(forma dim)')
            self.assertFalse(lex['senses'][0]['explanations_pt'])
        self.assertEqual(fem['lexical']['explanations_pt'][0]['text'],'algo ou pessoa vindo')
        self.assertEqual(masc['lexical']['explanations_pt'][0]['runs'],[6,7])

    def test_usage_is_not_a_gloss(self):
        row=self.record('141-0162')
        f=row['lexical']['forms'][-1]
        self.assertEqual(f['usage_notes_pt'],[dict(text='carinhoso',runs=[12])])
        self.assertNotIn('gloss_pt',f)
        self.assertEqual([e['pt'] for e in row['lexical']['examples']],['esse'])
        f.update(gloss_pt='carinhoso',gloss_runs=[12])
        with self.assertRaises(ValueError):
            check(row,self.schema)

    def test_stale_source(self):
        e=review_fixture('140-0164')
        e['lines'][1]['runs'][1]['text']='outra cidade'
        with self.assertRaisesRegex(ValueError,'Stale lexical decision'):
            parse(e)

    def test_counts_independent_of_order(self):
        rows=[self.record(k) for k in reversed(LAYOUT)]
        counts=audit(map(json.dumps,rows))['counts']
        self.assertEqual((counts['confirmed_translations'],counts['candidate_translations'],
                          counts['usage_notes'],counts['entry_explanations']),(6,1,1,3))
