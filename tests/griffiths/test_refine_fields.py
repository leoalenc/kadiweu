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
