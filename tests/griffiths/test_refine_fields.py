"""Independent fixtures and optional whole-dictionary regression tests."""
import json
import os
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'src/griffiths'))
from parse_entries import parse
from validate_entries import check, validator
from refine_fields import READINGS


def sample(*parts):
    lines = []
    for i, (text, role) in enumerate(parts):
        r = dict(text=text, role=role, span=i+1, offsets=[0,len(text)],
                 font='Fixture', bold=False, italic=False, size=11)
        if i>2 and parts[2][1]=="related_form":
            lines[-1]["runs"].append(r)
            continue
        lines.append(dict(page=10, column=1, tags=[], runs=[r]))
    return dict(id='kbc-010-0001', headword=parts[0][0], lines=lines)


class Refinement(unittest.TestCase):
    def test_annotation_and_replay(self):
        for role in ['note','italic_form','translation_candidate']:
            e = sample(('abc','head'),('um','gloss'),('xyz','related_form'),
                       ('(forma fem)',role))
            r = parse(e,'rules')
            self.assertEqual(r['source'],parse(e)['source'])
            f, = r['lexical']['forms']
            self.assertEqual(f['gender'],'feminine')
            self.assertNotIn('gloss_pt',f)
            self.assertFalse(r['lexical']['examples'])
            schema = validator()
            check(r,schema,e)
            with self.assertRaises(ValueError):
                check(r,schema)
            f['gender']='masculine'
            with self.assertRaises(ValueError):
                check(r,schema,e)

    def test_attachment(self):
        e = sample(('abc','head'),('1','sense_number'),('um','gloss'),
                   ('2','sense_number'),('dois','gloss'),
                   ('1º significado em contexto','explanation'))
        s = parse(e,'rules')['lexical']['senses']
        self.assertEqual(s[0]['explanations_pt'],['1º significado em contexto'])
        self.assertFalse(s[1]['explanations_pt'])

    def test_split(self):
        e = sample(('abc','head'),('um','gloss'),('-xyz(a','related_form'),
                   (')','related_form'),('fazer','translation_candidate'))
        r = parse(e,'rules')
        self.assertEqual(r['lexical']['examples'][0]['kbc'],'-xyz(a)')
        check(r,validator(),e)

    @unittest.skipUnless(os.getenv('GRIFFITHS_SEGMENTS'),'Set GRIFFITHS_SEGMENTS')
    def test_full_section(self):
        found = set()
        with open(os.environ['GRIFFITHS_SEGMENTS'],encoding='utf8') as stream:
            for line in stream:
                e = json.loads(line)
                base = parse(e)
                r = parse(e,'readings')
                self.assertEqual(base['source'],r['source'])
                if base['editorial']:
                    self.assertEqual(r['lexical'],base['lexical'])
                if r['id'] in READINGS:
                    found.add(r['id'])
                    stale = deepcopy(e)
                    stale['lines'][0]['runs'][0]['font']='Changed'
                    with self.assertRaisesRegex(ValueError,'Stale candidate'):
                        parse(stale,'readings')
                lex = r['lexical']
                if e['headword'] in ('limeedi','nimeedi'):
                    s = lex['senses'][-1]
                    self.assertEqual((s['gloss_pt'],s['number']),('moço',None))
                if e['headword'] in ('ninioxadi','nawodigijegi'):
                    self.assertIn('forma fem significa',lex['explanations_pt'][0]['text'])
        self.assertEqual(found,set(READINGS))

    @unittest.skipUnless(os.getenv('GRIFFITHS_SEGMENTS'),'Set GRIFFITHS_SEGMENTS')
    def test_final_four(self):
        expected = {'apolicaǥanaǥademigi','atematikaneǥegi','joaniǥiniaa','-noǥoja'}
        seen = set()
        schema = validator()
        with open(os.environ['GRIFFITHS_SEGMENTS'],encoding='utf8') as stream:
            for line in stream:
                e = json.loads(line)
                h = e['headword']
                if h not in expected:
                    continue
                seen.add(h)
                row = parse(e,'readings')
                check(row,schema,e)
                self.assertEqual(row['parse_status'],'candidate')
                self.assertFalse(row['unresolved'])
                lex = row['lexical']
                sense, = lex['senses']
                if h=='joaniǥiniaa':
                    self.assertIsNone(sense['gloss_pt'])
                    self.assertEqual(lex['explanations_pt'][0]['text'],'dando ênfase')
                    self.assertEqual(lex['forms'][0]['gloss_pt'],'foi esse')
                elif h=='-noǥoja':
                    f, = lex['forms']
                    self.assertEqual(f['text'],'-oǥojaka')
                    self.assertEqual(f['gloss_pt'],'comer na maneira de pássaro')
                    self.assertEqual(lex['relations'][0]['runs'],[4,5])
                    self.assertEqual(sense['gloss_pt'],'comer')
                    self.assertEqual(sense['explanations_pt'],['maneira de pássaro'])
                else:
                    self.assertTrue(any(f.get('gender')=='feminine' for f in lex['forms']))
                    self.assertEqual((sense['gloss_pt'],sense['explanations_pt']),
                        ('contador',['de histórias']) if h=='atematikaneǥegi' else ('cavaleiro',[]))
        self.assertEqual(seen,expected)

    def test_regular_gloss_after_label(self):
        e = sample(('abc','head'),('xyz','form'),('subst masc','label'),
                   ('um','explanation'),('dois','explanation'),('nota','explanation'))
        # Put the header on two lines and wrap the gloss across two more.
        runs = [r for line in e['lines'] for r in line['runs']]
        for r in runs[3:5]:
            r['size'] = 12
        baseline = parse(e)
        row = parse(e,'rules')
        self.assertEqual(row['source'],baseline['source'])
        self.assertIsNone(baseline['lexical']['senses'][0]['gloss_pt'])
        s, = row['lexical']['senses']
        self.assertEqual((s['gloss_pt'],s['explanations_pt']),('um dois',['nota']))
        runs[3]['size'] = 11
        self.assertIsNone(parse(e,'rules')['lexical']['senses'][0]['gloss_pt'])

    def test_related_gloss_on_same_line(self):
        e = sample(('abc','head'),('um','gloss'),('xyz','related_form'),('dois','gloss'))
        e['lines'][-1]['runs'][-1]['bold'] = True
        row = parse(e,'rules')
        self.assertEqual(row['lexical']['senses'][0]['gloss_pt'],'um')
        self.assertEqual(row['lexical']['forms'][0]['gloss_pt'],'dois')
        self.assertEqual(row['source'],parse(e)['source'])
        e['lines'][-1]['runs'][-1]['size'] = 12
        self.assertFalse(parse(e,'rules')['lexical']['examples'])

    @unittest.skipUnless(os.getenv('GRIFFITHS_SEGMENTS'), 'Set GRIFFITHS_SEGMENTS')
    def test_layout_audit_readings(self):
        glosses = {
            '-dinaxilake(tibece)': 'movimentar-se sem poder controlar',
            'ǥonowienoǥodi': 'encarregado, chefe de posto',
            'lamenaǥaneǥegi(tema)': 'divertimento dele (contra ele)',
            'linagi': 'pescoço, nuca',
            'nibatadi': 'tronco de árvore',
            'nitiiǥa': 'tinta preta para cerâmica',
            'niweewe': 'cupim de vaca',
            'notanigi': 'pessoa ou coisa rejeitada, desprezada',
        }
        pairs = {
            'etogo-wayo': ('wayo', 'ele voa'),
            'libeyaceǥegi': ('libeyaceǥe', 'mulher feia'),
            '-ilecati(tece)': ('-ilecatitibigimece liboonaǥadi', 'engrandecer'),
        }
        wanted = set(glosses) | set(pairs) | {'anodiotibece', 'loiigi'}
        found = set()
        with open(os.environ['GRIFFITHS_SEGMENTS'], encoding='utf8') as stream:
            for line in stream:
                e = json.loads(line)
                h = e['headword']
                if h not in wanted:
                    continue
                found.add(h)
                row = parse(e, 'readings')
                self.assertEqual(row['source'], parse(e, 'rules')['source'])
                lex = row['lexical']
                if h in glosses:
                    self.assertEqual(lex['senses'][-1]['gloss_pt'], glosses[h])
                elif h in pairs:
                    kbc, pt = pairs[h]
                    self.assertIn((kbc, pt), [(p['kbc'], p['pt']) for p in lex['examples']])
                    self.assertNotIn(pt, [f['text'] for f in lex['forms']])
                    self.assertNotIn(pt, lex['senses'][-1]['explanations_pt'])
                elif h=='anodiotibece':
                    self.assertEqual(lex['forms'][0]['annotation_pt']['text'],
                                     '(forma por pessoa não-Kadiwéu)')
                    self.assertEqual(len(lex['forms']), 2)
                else:
                    self.assertEqual(lex['notes'][0]['runs'], [9,10,11])
        self.assertEqual(found, wanted)

    @unittest.skipUnless(os.getenv('GRIFFITHS_SEGMENTS'), 'Set GRIFFITHS_SEGMENTS')
    def test_six_reviewed_decisions(self):
        pairs = {'japayo': (1, ['papaia', 'mamão']),
                 'lélaǥa': (2, ['brabo', 'com raiva']),
                 'malekidata': (1, ['início', 'primeiro tempo'])}
        wanted = set(pairs) | {'-dinati(ta)', 'eemoda', 'liniogo'}
        found = set()
        schema = validator()
        with open(os.environ['GRIFFITHS_SEGMENTS'], encoding='utf8') as stream:
            for line in stream:
                entry = json.loads(line)
                h = entry['headword']
                if h not in wanted:
                    continue
                found.add(h)
                row = parse(entry, 'readings')
                check(row, schema, entry)
                lex = row['lexical']
                senses = lex['senses']
                if h in pairs:
                    count, words = pairs[h]
                    self.assertEqual(len(senses), count)
                    s = senses[-1]
                    self.assertEqual(s['gloss_pt'], words[0])
                    self.assertFalse(s['explanations_pt'])
                    self.assertEqual([v['text'] for v in s['equivalents_pt']], words)
                    for v in s['equivalents_pt']:
                        self.assertEqual(v['text'], ' '.join(
                            row['source']['runs'][i]['text'] for i in v['runs']))
                    s['equivalents_pt'].pop()
                    with self.assertRaises(ValueError):
                        check(row, schema, entry)
                elif h=='-dinati(ta)':
                    self.assertEqual([s['number'] for s in senses], [1, 2, None])
                    self.assertEqual(senses[-1]['numbering'], 'unnumbered')
                    self.assertEqual(senses[1]['explanations_pt'], ['p.ex. pomada;'])
                    self.assertEqual(senses[2]['gloss_pt'], 'receber uma pessoa mas de má vontade')
                elif h=='eemoda':
                    self.assertEqual(len(senses), 1)
                    self.assertEqual(senses[0]['explanations_pt'], ['atitude  humilde - eu sou apenas'])
                else:
                    self.assertEqual(senses[1]['explanations_pt'], ['fim de tempo ou espaço'])
                    self.assertEqual(lex['notes'][-1]['kind'], 'plural_note')
                    self.assertEqual(lex['notes'][-1]['runs'], [10,11])
        self.assertEqual(found, wanted)
