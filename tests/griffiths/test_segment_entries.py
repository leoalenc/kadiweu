import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]/"src/griffiths"
sys.path.insert(0,str(ROOT))
import segment_entries as seg
from preview_segments import preview


def span(text, x, y, size, order):
    return dict(text_reviewed=text, glyphs=[[1,[x+i*5,y],[]] for i in range(len(text))],
                font="BRBSILSophiaBold", size=size, bold=True, italic=False, order=order)


class Segmentation(unittest.TestCase):
    def test_bands_and_page_carry(self):
        pages = [dict(page=10,spans=[span("b",320,80,14,0),span("a",72,140,14,1),
                     span("B - b",290,190,16,2),span("c",72,240,14,3)]),
                 dict(page=11,spans=[span("d",80,90,11,0)])]
        rows = list(seg.segment(pages,dict(furniture=[])))
        self.assertEqual([e["headword"] for e in rows],["a","b","c"])
        self.assertEqual(rows[-1]["flags"],["cross_page"])

    def test_multiline_span(self):
        s = span("abc def",72,100,11,0)
        for g in s["glyphs"][4:]:
            g[1][1] += 13
        self.assertEqual([f["text"] for f in seg.fragments(dict(spans=[s]))],["abc","def"])

    @unittest.skipUnless(os.getenv("GRIFFITHS_REVIEWED"),"Set GRIFFITHS_REVIEWED")
    def test_dictionary(self):
        source = Path(os.environ["GRIFFITHS_REVIEWED"])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"seg"
            subprocess.check_call([sys.executable,ROOT/"segment_entries.py",source,"-o",out])
            rows = list(map(json.loads,(out/"entries.jsonl").read_bytes().splitlines()))
            report = json.loads((out/"layout.jsonl").read_bytes())
        self.assertEqual(len(rows),3720)
        ids = [e["id"] for e in rows]
        self.assertEqual(ids,sorted(set(ids)))
        resource = json.loads(seg.RESOURCE.read_bytes())
        expected = {d["id"]:d["decision"] for d in resource["decisions"]}
        self.assertEqual(len(expected),16)
        self.assertEqual(report["adjudicated"],expected)
        self.assertEqual(report["pending"],{})
        self.assertEqual({e["id"]:e["review"]["decision"] for e in rows if "review" in e},expected)
        for e in rows:
            if e["id"] in expected:
                self.assertIn('data-status="adjudicated"', preview(e))
            e.pop("review",None)
        # Entire Phase 3 baseline, excluding only the retired local mapping metadata.
        payload = json.dumps(rows,sort_keys=True,ensure_ascii=False).encode()
        self.assertEqual(hashlib.sha256(payload).hexdigest(),"c5d9ec0579a044fcc3ed047982f67b12639e03c57efbbf8ef068eb1fbb10228b")
        sample = next(e for e in rows if e["id"] in expected)
        sample["lines"][0]["text"] += "!"
        seg.adjudicate(rows,resource,report)
        self.assertEqual(report["pending"],{sample["id"]:"changed_entry"})
        self.assertIn('data-status="pending"',preview(sample))
        sample["lines"][0]["text"] = sample["lines"][0]["text"][:-1]
        self.assertEqual([e["headword"] for e in rows if "check_numbering" in e["flags"]],["-idele"])
        self.assertEqual([m["number"] for e in rows if e["headword"]=="wetiǥa"
                          for m in e["sense_markers"]],[1,2])
        self.assertEqual(sum(e["headword"].startswith("Ǥ") for e in rows),4)
        self.assertEqual(len(report["furniture"]),185)
        self.assertEqual([e["headword"] for e in rows if "cross_column" in e["flags"]],
                         ["loxooxegi","xaanto"])
        self.assertEqual(sum(e["headword"]=="-acilo" for e in rows),2)
        sample = next(e for e in rows if e["headword"]=="nigotaǥa")
        self.assertEqual(sample["lines"][1]["text"],"ǥanigotaǥa sua cidade")
        self.assertEqual([e["headword"] for e in rows if "exception" in e["flags"]],
                         ["-bodigi","eǥidokee","jayogo"])
        runs = [(f["page"],f) for f in report["furniture"]]
        runs.extend((l["page"],r) for e in rows for l in e["lines"] for r in l["runs"])
        covered = {}
        for n,r in runs:
            a,b = r["offsets"]
            for i,c in enumerate(r.get("source_text",r["text"]),a):
                if not c.isspace():
                    key = (n,r["span"],i)
                    self.assertNotIn(key,covered)
                    covered[key] = c
            self.assertEqual(b-a,len(r["text"]))
        for p in seg.section(source):
            for s in p["spans"]:
                for i,c in enumerate(s["text_reviewed"]):
                    if not c.isspace():
                        self.assertEqual(covered.pop((p["page"],s["order"],i)),c)
        self.assertFalse(covered)
