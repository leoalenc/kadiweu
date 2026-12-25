"""Run from repository root with unittest discovery."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import pymupdf as pdf

SCRIPT = Path(__file__).resolve().parents[2] / "src/griffiths/inspect_pdf.py"
SOURCE = os.environ.get("KDDICT_PDF")


def run(*args, check=True):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, check=check)


class Inspection(unittest.TestCase):
    def test_raw_and_blank(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.pdf"
            with pdf.open() as doc:
                doc.new_page().insert_text((40, 40), "-o 2º")
                doc.new_page()
                doc.save(path)
            report = json.loads(run(path).stdout)
            self.assertEqual([p["characters"] for p in report["pages"]], [5, 0])
            self.assertEqual(report["non_sophia_ordinals"][0]["context"], "-o 2º")
            self.assertFalse(run(path, "-o", path, check=False).returncode == 0)
            self.assertEqual(report, json.loads(run(path).stdout))

    @unittest.skipUnless(SOURCE, "Set KDDICT_PDF for the complete dictionary")
    def test_dictionary(self):
        raw = run(SOURCE).stdout
        self.assertEqual(raw, run(SOURCE).stdout)
        r = json.loads(raw)
        self.assertEqual(r["sha256"], "95c5b4b6c9a4f8fd09a5df6b2caefd88cd4a09856c200c4aa802325eea6aaaf0")
        self.assertEqual(r["page_count"], 348)
        self.assertEqual([p["page"] for p in r["pages"] if not p["characters"]], [7])
        self.assertEqual(r["character_count"], 640776)
        self.assertEqual(sum(i["count"] for i in r["inventory"]), r["character_count"])
        self.assertEqual(len(r["fonts"]), 10)
        self.assertFalse(any(f["to_unicode"] for f in r["fonts"]))
        sophia = {f["xref"] for f in r["fonts"] if f["name"].startswith("BRBSILSophia")}
        self.assertEqual(sophia, {f["xref"] for f in r["fonts"] if f["embedded"]})
        self.assertEqual(len(sophia), 4)
        for char, gid, expected in [("o", 81, 18196), ("º", 130, 11008)]:
            rows = [i for i in r["inventory"] if i["xref"] in sophia and i["character"] == char]
            self.assertEqual({i["gid"] for i in rows}, {gid})
            self.assertEqual(sum(i["count"] for i in rows), expected)
        exceptions = r["non_sophia_ordinals"]
        self.assertEqual(len(exceptions), 11)
        self.assertEqual([e["page"] for e in exceptions if "2º" not in e["context"]], [9, 66, 227])
