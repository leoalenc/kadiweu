"""Unit tests plus full regression with GRIFFITHS_RAW or KDDICT_PDF."""
from collections import Counter
import filecmp
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2] / "src/griffiths"
sys.path.insert(0, str(ROOT))
import normalize_orthography as norm

RAW = os.environ.get("GRIFFITHS_RAW")
PDF = os.environ.get("KDDICT_PDF")


class Orthography(unittest.TestCase):
    def test_font_and_glyph(self):
        for font, gid, expected in [
                ("BRBSILSophiaBold", 130, "nigotaǥa"),
                ("BRBSILSophiaBold", 81, "nigotaºa"),
                ("TimesNewRomanPSMT", 130, "nigotaºa")]:
            s = dict(order=0, text="nigotaºa", font=font, xref=1,
                     glyphs=[[81]] * 6 + [[gid], [67]])
            events = []
            norm.normalize_span(s, 140, Counter(), events)
            self.assertEqual(s["text_restored"], expected)
            self.assertEqual(s["text_project"], expected.replace("ǥ", "G").replace("Ǥ", "G"))
            self.assertEqual(events[0]["offset"], 6)

    def test_uppercase(self):
        for font, gid, expected in [
                ("BRBSILSophiaBold",203,"Ǥǥ"), ("BRBSILSophiaBoldItalic",203,"Ǥǥ"),
                ("BRBSILSophiaBold",130,"šǥ"), ("BRBSILSophia",203,"šǥ"),
                ("TimesNewRomanPSMT",203,"šº")]:
            s = dict(order=0,text="šº",font=font,xref=1,glyphs=[[gid],[130]])
            events = []
            norm.normalize_span(s, 1, Counter(), events)
            self.assertEqual(s["text_restored"], expected)
            self.assertEqual(s["text_project"], expected.replace("Ǥ","G").replace("ǥ","G"))
            self.assertEqual(s["text"], "šº")
            self.assertEqual(sum(e["reason"]=="sophia_glyph_203" for e in events),
                             int(expected.startswith("Ǥ")))

    def test_nfc(self):
        s = dict(order=0, text="2º cafe\u0301", font="TimesNewRomanPSMT",
                 xref=2, glyphs=[[1]] * 8)
        norm.normalize_span(s, 1, Counter(), [])
        self.assertEqual(s["text_project"], "2º café")
        self.assertEqual(len(s["text"]), 8)

    def test_no_overwrite_or_partial_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, out, report = [Path(tmp)/p for p in ("raw", "out", "report")]
            source.write_bytes(b"")
            with self.assertRaises(FileExistsError):
                norm.run(source, out, source)
            self.assertFalse(out.exists())
            with self.assertRaises(ValueError):
                norm.run(source, out, report)
            self.assertFalse(out.exists() or report.exists())
            self.assertTrue(source.exists())

    @unittest.skipUnless(RAW or PDF, "Set GRIFFITHS_RAW or KDDICT_PDF")
    def test_dictionary(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            raw = Path(RAW) if RAW else base / "raw.gz"
            if not RAW:
                subprocess.check_call([sys.executable, ROOT/"extract_pdf.py", PDF,
                                       "-o", base/"raw.jsonl.gz"])
                raw = base/"raw.jsonl.gz"
            a, b, c, d = [base/p for p in ("a.gz", "b.json", "c.gz", "d.json")]
            norm.run(raw, a, b)
            audit = json.loads(b.read_bytes())
            self.assertEqual(audit["counts"], dict(pages=348, spans=62232,
                characters=640776, nfc_spans=0, ordinary_o=18196, ordinal=8,
                review=3, sophia_glyph_203=10, sophia_glyph_130=11008))
            self.assertEqual([e["page"] for e in audit["events"]
                              if e["reason"] == "review"], [9, 66, 227])
            events = iter(audit["events"])
            opener = gzip.open if raw.suffix == ".gz" else open
            with opener(raw, "rb") as original, gzip.open(a, "rb") as result:
                for line in original:
                    p, q = json.loads(line), json.loads(next(result))
                    for s in q["spans"]:
                        text = s["text"]
                        expected = text.replace("º", "ǥ").replace("š", "Ǥ") if s["font"].startswith("BRBSILSophia") else text
                        self.assertEqual(s.pop("text_restored"), expected)
                        self.assertEqual(s.pop("text_project"), expected.replace("ǥ", "G").replace("Ǥ", "G"))
                        for i, ch in enumerate(text):
                            if ch in "ºš":
                                e = next(events)
                                self.assertEqual((e["page"], e["order"], e["offset"], e["result"]),
                                                 (p["page"], s["order"], i, expected[i]))
                    self.assertEqual(p, q)
                self.assertFalse(result.read())
            self.assertIsNone(next(events, None))
            norm.run(a, c, d)
            for first, second in [(a, c), (b, d)]:
                self.assertTrue(filecmp.cmp(first, second, shallow=False))
