"""Run from the repository root with python3 tests/test_kadiweu_determiners.py."""
import csv
import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from kadiweu_morphology import determiner_features
from kadiweu_et_morphology import add_features, enrich_conllu_text


def parse(bundle):
    return dict(item.split("=", 1) for item in bundle.split("|") if "=" in item)


class DeterminerTests(unittest.TestCase):
    def test_paradigms(self):
        for root, cls, plural in [
            ("da", "Standing", "idoa"), ("ni", "Sitting", "iniwa"),
            ("di", "Lying", "idiwa"), ("jo", "Going", "ijoa"),
            ("ca", "Absent", "icoa"), ("na", "Coming", "inoa"),
        ]:
            for base, gender, number in [
                ("a"+root, "Fem", "Sing"), ("i"+root, "Masc", "Sing"),
                (plural, "Masc", "Plur"),
            ]:
                for prefix in ("", "nG", "n"+base[0]+"G"):
                    word = prefix + base
                    expected = dict(Gender=gender, Number=number, NumClass=cls, PronType="Dem")
                    if prefix:
                        expected["Deixis"] = "Prox"
                    self.assertEqual(determiner_features(word), expected, word)
                    bundle = add_features("_", word, upos="DET", xpos="D")
                    self.assertEqual(parse(bundle), expected, word)
                    self.assertEqual(add_features(bundle, word, upos="DET", xpos="D"), bundle)

    def test_edges(self):
        for variant, standard in [("ijowa","ijoa"), ("NiGidowa","niGidoa"),
                                  ("niǥijo","niGijo"), ("icowa","icoa")]:
            self.assertEqual(determiner_features(variant), determiner_features(standard))
        for word in ("eliodi", "ijotawece", "ijoatawece", "nigida", "xidi"):
            self.assertFalse(determiner_features(word))
        for pos in ("NOUN", "VERB", "PRON"):
            self.assertNotIn("PronType=Dem", add_features("_", "idi", upos=pos))
        self.assertNotIn("Deixis", add_features("_", "etidi", "et", "VERB"))
        for field in ("CorrectForm","StandardForm"):
            row = f"1\tunknown\t_\tDET\tD\t_\t0\troot\t_\t{field}=niGida\n"
            text = enrich_conllu_text(row)[0]
            self.assertIn("Deixis=Prox", text)
            self.assertEqual(text, enrich_conllu_text(text)[0])
        err = io.StringIO()
        with redirect_stderr(err):
            feats = add_features("Number=Plur", "idi", upos="DET", context="uid word 2")
        self.assertEqual(parse(feats)["Number"], "Plur")
        self.assertIn("uid word 2 idi", err.getvalue())
        self.assertIn("Number=Sing", err.getvalue())

    def test_three_exports(self):
        actual = {}
        for name in ("hil-data", "ped-gramm", "van-data"):
            run = subprocess.run(
                [sys.executable, "src/kadiweu_json_to_conllu.py", "--dependency-predictions",
                 "done", f"data/{name}.json"], cwd=ROOT, capture_output=True, encoding="utf8")
            self.assertEqual(run.returncode, 0, run.stderr[-1200:])
            uid = None
            for line in run.stdout.splitlines():
                if line.startswith("# sent_uid = "):
                    uid = line.split(" = ",1)[1]
                cols = line.split("\t")
                if len(cols) == 10 and cols[0].isdigit():
                    key = uid, cols[0]
                    self.assertNotIn(key, actual)
                    actual[key] = cols
        with Path(__file__).with_name("determiners.tsv").open(encoding="utf8") as stream:
            cases = list(csv.DictReader(stream, delimiter="\t"))
        self.assertEqual(len(cases), 127)
        for row in cases:
            with self.subTest(sentence=row["sent_id"], word=row["id"]):
                cols = actual[row["sent_uid"], row["id"]]
                self.assertEqual((cols[1], cols[3]), (row["form"], "DET"))
                feats = parse(cols[5])
                for key in ("Number", "Gender", "NumClass", "PronType", "Deixis"):
                    self.assertEqual(feats.get(key, "_"), row[key], key)
                if row["form"] == "ijotawece":
                    self.assertEqual(cols[5], "Gender=Masc|NumClass=Going")


if __name__ == "__main__":
    unittest.main()
