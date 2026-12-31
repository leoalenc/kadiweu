import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import nominal_predication as audit


class AgreementTests(unittest.TestCase):
    def setUp(self):
        self.token = dict(p=1, v="Libiniena", t="N$")
        self.sentence = dict(uid="abc", text="Libiniena", status="DONE",
                             struct=dict(tokens=[self.token]))
        self.doc = {"pages": [{"sentences": [self.sentence]}]}
        self.ud = ("# sent_uid = abc\n# sent_id = example-1\n"
                   "1\tlibiniena\tbinie\tNOUN\tN$\tGender=Fem\t0\troot\t_\t_")

    def records(self, text=""):
        return [dict(zip(audit.FIELDS, row)) for row in audit.rows(
            "example", self.doc, audit.index_ud(text), set(), "test")]

    def test_missing_ud_and_splits(self):
        row, = self.records()
        self.assertEqual(row["TBP_status"], "DONE")
        self.assertEqual(row["TBP_splits"], "")
        self.assertEqual(row["UD_id"], "")
        self.assertEqual(row["Number"], "NA")

    def test_no_explicit_subject(self):
        row, = self.records(self.ud)
        self.assertEqual(row["Predicate"], "libiniena")
        self.assertEqual(row["Gender"], "NA")

    def test_uid_alignment_and_direct_subject(self):
        row, = self.records(self.ud.replace("example-1", "other-7") +
                            "\n2\tx\tx\tNOUN\tN\tGender=Masc\t3\tnsubj\t_\t_"
                            "\n3\ty\ty\tNOUN\tN\tGender=Fem\t1\tnsubj\t_\t_")
        self.assertEqual(row["Subject"], "y")
        self.assertEqual(row["Gender"], "match")

    def test_features(self):
        self.assertEqual(audit.compare("Number[psor]=Sing", "Number=Sing", "Number"), "NA")
        self.assertEqual(audit.compare("Gender=Fem,Masc", "Gender=Masc", "Gender"), "mixed")
        self.assertEqual(audit.compare("Number=Sing", "Number=Plur", "Number"), "different")

    def test_duplicate_ids(self):
        with self.assertRaises(ValueError):
            self.records(self.ud + "\n\n" + self.ud)
        self.doc["pages"].append(self.doc["pages"][0])
        with self.assertRaises(ValueError):
            self.records()

    def test_ambiguous_target(self):
        with self.assertRaises(ValueError):
            self.records(self.ud + "\n2\tlibiniena\tbinie\tNOUN\tN$\t_\t1\tconj\t_\t_")


if __name__ == "__main__":
    unittest.main()
