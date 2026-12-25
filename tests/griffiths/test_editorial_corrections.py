"""Regression checks for #195. Set GRIFFITHS_NORMALIZED for the full run."""
import filecmp
import gzip
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src/griffiths"))
import apply_editorial_corrections as editor

SOURCE = os.environ.get("GRIFFITHS_NORMALIZED")


class EditorialCorrections(unittest.TestCase):
    def test_guards(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            data = json.loads(editor.RESOURCE.read_bytes())
            data["decisions"][0]["status"] = "pending"
            path.write_bytes(json.dumps(data).encode())
            with self.assertRaises(ValueError):
                editor.decisions(path)
            with self.assertRaises(FileExistsError):
                editor.run(path, path)
            output = Path(tmp) / "out.gz"
            path.write_bytes(b"")
            with self.assertRaises(ValueError):
                editor.run(path, output)
            self.assertFalse(output.exists())

    @unittest.skipUnless(SOURCE, "Set GRIFFITHS_NORMALIZED")
    def test_full_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp)/"a.gz", Path(tmp)/"b.gz"
            stats = editor.run(Path(SOURCE), a)
            self.assertEqual(stats, dict(pages=348, corrections=3, restored_ǥ=11008,
                                         reviewed_Ǥ=10, reviewed_ǥ=11011, ordinals=8, unresolved=0))
            expected = {(9, 15): (1203, "aǥ-ele"), (66, 215): (4, "ǥomaadotaadi"),
                        (227, 33): (4, "metaǥa")}
            opener = gzip.open if SOURCE.endswith(".gz") else open
            with opener(SOURCE, "rb") as src, gzip.open(a, "rb") as result:
                for line in src:
                    p, q = json.loads(line), json.loads(next(result))
                    for s in p["spans"]:
                        value = s["text_restored"]
                        target = expected.pop((p["page"], s["order"]), None)
                        if target:
                            i, word = target
                            self.assertEqual(value[i], "º")
                            value = value[:i] + "ǥ" + value[i+1:]
                            self.assertIn(word, value)
                            s["text_project"] = value.replace("ǥ", "G")
                        self.assertEqual(s["text_project"], value.replace("Ǥ","G").replace("ǥ","G"))
                        s["text_reviewed"] = value
                    self.assertEqual(p, q)
                self.assertFalse(result.read())
            self.assertFalse(expected)
            editor.run(a, b)
            self.assertTrue(filecmp.cmp(a, b, shallow=False))
