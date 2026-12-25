"""Synthetic CLI checks and optional full Griffiths trace comparison."""
from collections import Counter, defaultdict
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[2] / "src/griffiths"
SOURCE = os.environ.get("KDDICT_PDF")


def run(*args, check=True):
    return subprocess.run([sys.executable, ROOT / "extract_pdf.py", *args],
                          capture_output=True, check=check)


class Extraction(unittest.TestCase):
    def test_order_and_styles(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.pdf"
            out = Path(tmp) / "sample.jsonl.gz"
            with pdf.open() as doc:
                page = doc.new_page()
                page.insert_text((200, 90), "-oº", fontname="tibi")
                page.insert_text((40, 40), "2º")
                doc.new_page()
                doc.save(src)
            raw = run(src).stdout
            first, blank = map(json.loads, raw.splitlines())
            self.assertEqual(blank["spans"], [])
            spans = first["spans"]
            self.assertEqual([s["text"] for s in spans], ["-oº", "2º"])
            self.assertTrue(spans[0]["bold"] and spans[0]["italic"])
            self.assertFalse(spans[1]["italic"])
            run(src, "-o", out)
            self.assertNotEqual(run(src, "-o", out, check=False).returncode, 0)
            self.assertEqual(gzip.decompress(out.read_bytes()), raw)
            bad = Path(tmp) / "bad.jsonl"
            self.assertNotEqual(run(out, "-o", bad, check=False).returncode, 0)
            self.assertFalse(bad.exists())

    @unittest.skipUnless(SOURCE, "Set KDDICT_PDF for the complete dictionary")
    def test_all_pages(self):
        report = json.loads(subprocess.check_output(
            [sys.executable, ROOT / "inspect_pdf.py", SOURCE]))
        counts = Counter()
        pages = defaultdict(set)
        with tempfile.TemporaryDirectory() as tmp, pdf.open(SOURCE) as doc:
            out = Path(tmp) / "raw.jsonl.gz"
            run(SOURCE, "-o", out)
            with gzip.open(out, "rt", encoding="utf-8") as lines:
                for n, page in enumerate(doc, 1):
                    rec = json.loads(next(lines))
                    self.assertEqual(rec["page"], n)
                    self.assertEqual(rec["source"]["sha256"], report["sha256"])
                    self.assertEqual(rec["characters"], report["pages"][n-1]["characters"])
                    traces = page.get_texttrace()
                    self.assertEqual(len(rec["spans"]), len(traces))
                    for i, s in enumerate(rec["spans"]):
                        t = traces[i]
                        self.assertEqual(s["order"], i)
                        for key in ("seqno", "font", "flags", "size"):
                            self.assertEqual(s[key], t[key])
                        self.assertEqual(len(s["text"]), len(s["glyphs"]))
                        self.assertEqual(len(s["text"]), len(t["chars"]))
                        for c, glyph in zip(s["text"], s["glyphs"]):
                            key = (s["xref"], c, glyph[0])
                            counts[key] += 1
                            pages[key].add(n)
                        actual = [(ord(c), gid, tuple(origin), tuple(box))
                                  for c, (gid, origin, box) in zip(s["text"], s["glyphs"])]
                        self.assertEqual(actual, list(t["chars"]))
                self.assertEqual(lines.read(), "")
        self.assertEqual(len(counts), len(report["inventory"]))
        for row in report["inventory"]:
            key = (row["xref"], row["character"], row["gid"])
            self.assertEqual(counts[key], row["count"])
            self.assertEqual(sorted(pages[key]), row["pages"])
