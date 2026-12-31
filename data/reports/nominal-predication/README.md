# Beautiful agreement audit (#203)

From the repository root with Python 3.8 or newer, run

```sh
python3 src/nominal_predication.py --check
python3 tests/test_nominal_predication.py
```

Omit `--check` to regenerate `beautiful-agreement.tsv`. Use `--output PATH`
for a separate copy. Check mode exits nonzero for missing or different output.
The TSV uses UTF-8 and CRLF to reproduce the original report.

Each row starts with a TBP token containing `binien` (case insensitive)
from ped-gramm, hil-data or van-data, including REVIEW sentences.
The position is the one-based sentence ordinal across pages. The join
uses sentence UID against data/treebank/kbc_unicamp-ud-test.conllu.
A unique family token is paired within the sentence. Repeated matches
require matching positions and forms. Ambiguous matches stop generation.
Missing UD sentences or tokens stay visible with empty fields.
UD-only occurrences are reported on stderr.

TBP spans show the annotated NP-SBJ and NP-PRD chunks. DONE concerns
syntax only. Blank splits indicate missing segmentation and populated
splits reproduce the developing annotation without validation.
UD columns retain the matched word even when it is not a predicate
(e.g. van-data-43). Comparisons use only its direct nsubj and the exact
Number and Gender keys. NA indicates missing evidence. Mixed values
are reported separately. Differences are review candidates, including
possible plural gender neutralization. They do not trigger corrections.

Commit preserves b470962 for the original four input files. Otherwise
it records the latest input commit visible in Git history, HEAD with
a dirty suffix for local input edits, or unknown without Git. A shallow
clone without the baseline may therefore differ in provenance.
