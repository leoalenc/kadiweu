import json
import os
from pathlib import Path
import sys
import unittest
from collections import Counter

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src/griffiths'))
from reverse_vocabulary import SOURCE, extract, link, vocabulary, key


def line(n,*items):
    return dict(page=178, column=1, runs=[
        dict(span=n+i, offsets=[0,len(t)], text=t, x=x, size=size)
        for i,(x,size,t) in enumerate(items)])


class Reverse(unittest.TestCase):
    def test_wrap_and_split(self):
        e, = vocabulary([line(0,(72,13,'uma')),line(1,(110,13,'coisa')),
                         line(2,(130,12,'-'),(134,12,'abc'),(155,10,';'),(160,12,'def'))])
        self.assertEqual(e['portuguese'],'uma coisa')
        self.assertEqual([q['kbc'] for q in e['equivalents']],['-abc','def'])
        self.assertNotEqual(key('-abc'),key('abc'))

    def test_exact_links(self):
        e, = vocabulary([line(0,(72,13,'teste'),(135,12,'a;b;c;d'))])
        def row(i,h):
            return dict(id=i,source=dict(pdf_sha256=SOURCE),
                        lexical=dict(headword=h,forms=[dict(text='b',kind='related',run=1)]))
        back = link([e],[row('1','a'),row('2','a'),row('3','c')])
        self.assertEqual([q['status'] for q in e['equivalents']],
                         ['multiple_heads','multiple_forms','head_only','unmatched'])
        self.assertEqual(len(back['1']),2)

    def test_orphan(self):
        with self.assertRaises(ValueError):
            list(vocabulary([line(0,(120,12,'abc'))]))

    @unittest.skipUnless(os.getenv('GRIFFITHS_REVIEWED') and os.getenv('GRIFFITHS_READINGS'),
                         'Set GRIFFITHS_REVIEWED and GRIFFITHS_READINGS')
    def test_section(self):
        entries, furniture = extract(Path(os.environ['GRIFFITHS_REVIEWED']))
        self.assertEqual(len(entries),3530)
        self.assertEqual(len(furniture),86)
        self.assertEqual(sum(len(e['lines']) for e in entries),4653)
        self.assertEqual([entries[0]['portuguese'],entries[-1]['portuguese']],
                         ['a noite passada','zombar'])
        with open(os.environ['GRIFFITHS_READINGS'],encoding='utf8') as f:
            back = link(entries,map(json.loads,f))
        pairs = [q for e in entries for q in e['equivalents']]
        self.assertEqual(len(pairs),4415)
        self.assertEqual(sum(map(len,back.values())),sum(len(q['candidates']) for q in pairs))
        self.assertEqual(Counter(q['status'] for q in pairs),
                         dict(head_only=2458,head_plus_forms=1843,multiple_heads=34,
                              form_only=12,multiple_forms=3,unmatched=65))
