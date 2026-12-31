import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sena import extract as ex


class TestSena(unittest.TestCase):
    def test_span_and_exact(self):
        refs = [(ex.norm("A bǥ."), {"uid": "1"}), (ex.norm("A bG c"), {"uid": "2"})]
        self.assertEqual([x["match"] for x in ex.candidates("a bG", refs)],
                         ["normalized_sentence", "normalized_span"])
        self.assertEqual(ex.candidates("a", refs), [])
        self.assertEqual(ex.candidates("a bGG", refs), [])

    def test_wrong_pdf(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "bad.pdf"
            p.write_bytes(b"unexpected edition")
            with self.assertRaises(ValueError):
                ex.read_pdf(p)

    def test_line_mapping(self):
        keys = [r.split()[0] for r in (ex.BASE / "anchors.tsv").read_text().splitlines()]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(list(map(int, keys)), sorted(map(int, keys)))

    @unittest.skipUnless(os.environ.get("SENA_PDF"), "set SENA_PDF for PDF test")
    def test_edition(self):
        lines = ex.read_pdf(Path(os.environ["SENA_PDF"]))
        records, index = ex.build(lines, list(ex.references()))
        self.assertEqual((len(index), len(records)), (145, 111))
        by_id = {r["id"]: r for r in records}
        self.assertEqual(len(by_id), len(records))
        self.assertEqual(len([i for i in index if "rows" in i]), 5)
        self.assertEqual(by_id["sena-2025-112-01"]["segmentation"].split()[-1],
                         "l-ibinie-na-gi")
        self.assertIn("coda laxokodi", by_id["sena-2025-128-01"]["form"])
        item = by_id["sena-2025-088-01"]
        self.assertEqual(item["page"], 80)
        self.assertEqual(item["raw"]["translation"][0]["page"], 81)
        self.assertIsNone(by_id["sena-2025-034-01"]["translation"])
        self.assertEqual(ex.render(records, index), ex.render(*ex.build(
            lines, list(ex.references()))))


if __name__ == "__main__":
    unittest.main()
