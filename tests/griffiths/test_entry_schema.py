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
