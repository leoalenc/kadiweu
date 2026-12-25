import json
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src/griffiths"))
from profile_tbp_lexicon import profile


class Profile(unittest.TestCase):
    def test_missing_false_and_multiple_forms(self):
        data = [dict(uid="x", name="ǥa", startHyphen=False, variants=["y","-wa"]),
                dict(uid="y", name="Ga", related=[{"entry":"x"}])]
        r = profile(data)
        self.assertEqual(r["startHyphen"]["all"], {"False":1, "<missing>":1})
        self.assertEqual(r["fields"]["startHyphen"]["filled"], 1)
        self.assertEqual(r["comparison_keys"], 1)
        self.assertEqual(r["distinct_uids"], 2)
        self.assertEqual(r["links"]["variants"]["other_strings"], 1)
        self.assertEqual(r["links"]["variants"]["resolved"], 1)
        self.assertEqual(data[0]["name"], "ǥa")

    def test_ambiguous_and_unmatched(self):
        r = profile([dict(uid="x",name="a",variants=["x", "0"*32]),
                     dict(uid="x",name="b",senses=[{"definition":" "}])])
        self.assertEqual(r["links"]["variants"]["ambiguous"], 1)
        self.assertEqual(r["links"]["variants"]["unmatched_uuid"], 1)
        self.assertEqual(r["defined_senses"], 0)

    @unittest.skipUnless(os.getenv("TBP_LEXICON"), "Set TBP_LEXICON to the Phase 2A snapshot")
    def test_snapshot(self):
        r = profile(json.loads(Path(os.environ["TBP_LEXICON"]).read_bytes()))
        self.assertEqual((r["entries"], r["distinct_uids"], r["distinct_names"]), (7360,7360,6752))
        self.assertEqual(r["startHyphen"]["all"]["True"],805)
        self.assertEqual(r["mixed_name_plural"],713)
        self.assertEqual(r["nested"]["senses"]["items"],7212)
        self.assertEqual(r["links"]["variants"]["other_strings"],4)
        self.assertEqual(r["links"]["related"]["unmatched_uuid"],17)
        self.assertEqual(r["links"]["related"]["distinct_unmatched_uuid"],13)
