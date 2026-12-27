# Phase 5 · Manual validation of 100 entries

The reference is under construction. The 1.2.0 converter supplies proposals.
Only explicit reviewer decisions produce reference values. Do not publish
the generated PDF excerpts, proposals or decisions with this code.

## Frozen cohort

The selection unit is an entry ID, including both -acilo homonyms.
The manifest data/griffiths/resources/pilot_100.json fixes the 100 IDs,
their strata and review prompts. The order follows the dictionary.
The 50 targeted entries include all eight lexical adjudications, both column
continuations, ordinary o, ǥ and Ǥ, ordinal º, the p. 66 font error,
implicit numbering, missing labels, mixed labels and contrasting plurals.
Seven are structurally partial. Four targeted slots use the lowest hash
among remaining loan, speaker, synonym and five-sense examples in that order.

The other 50 exclude those 50 IDs. Classify subst with priority (including
mixed labels), then the first grammatical label, grouping rare labels as
outros. Allocate by largest remainder over the 3,670 remaining records.
Within each stratum take the lowest SHA-256 values of the UTF-8 string
`griffiths-pilot-1/` followed by the final eight ID characters (e.g.
010-0003). The fixed IDs, rather than labels predicted by future versions,
determine membership in later runs.

| Group | subst | vt | vi | adj | adv | dem | núm | loc | pro | outros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Stratified | 24 | 8 | 6 | 2 | 2 | 1 | 1 | 1 | 1 | 4 |

The pilot covers 75 PDF pages, 713 runs and 20 multisense records.
The text contains 565 lowercase o, 138 ǥ, two Ǥ and three ordinal º.
These are counts, not evidence of accuracy. Pages 9 and 227 fall outside
the section. Selection is partly purposive, labels are provisional and the
targeted group includes development cases. Report both groups separately.
Do not extrapolate an overall accuracy to the whole dictionary.

## Generate locally

The ready-made review.html already contains the page excerpts. To rebuild,
use Python 3.8+ and PyMuPDF (the project uses 1.24.11). Export KDDICT_PDF,
GRIFFITHS_REVIEWED and GRIFFITHS_SEGMENTS for the same post-#197 run.
Use a new output directory. All commands start at the repository root.

```bash
base="$PWD/data/griffiths"
export GRIFFITHS_PILOT_RECORDS="$base/segmented/phase4-1.2/lexicon.jsonl"
pilot="$base/reports/phase5"
python3 src/griffiths/pilot.py build --pdf "$KDDICT_PDF" \
  --reviewed "$GRIFFITHS_REVIEWED" --segments "$GRIFFITHS_SEGMENTS" \
  --records "$GRIFFITHS_PILOT_RECORDS" --out "$pilot"
xdg-open "$pilot/review.html"
```

## Review in Portuguese

Open review.html locally in a modern browser. Enter your name. Inspect
the printed region and adjacent lines before looking at the suggestions.
Check each of Caracteres, Limites and Campos separately. The bar at the
left identifies the proposed range. Full PDF pages should be consulted
when context is missing. Confirm an unchanged proposal, edit the JSON
and save a justified correction, or defer with a note. If a correction
involves a missing span address or a change in run count, defer and describe
it. A deferred decision is never counted as an acceptance. Reopen a
decision to replace it. Export after every session and save successive
copies. Local browser storage may be disabled or cleared. Import the most
recent JSON to resume. Keep the original proposals.json with that review.

Suggested first batch (pilot numbers, not PDF pages):

- 1, 3–5, 39, 71, 79–81 for familiar controls.
- 43, 87 and 89 for field errors visible on inspection. In 43 the closing
  parenthesis of -owoce(tege) is absent in forms, examples and relations.
  In 87 oǥoa, the “2º significado” explanation appears as a variant.
  In 89 -oke(tege), the explicit second-sense explanation is attached to
  the third sense. Confirm against the original before recording corrections.
- 67 and 97 for column breaks. The entire proposed entry must be visible
  across both images. 32 tests an already adjudicated printed º.

The seven partial entries are 11, 22, 43, 51, 55, 59 and 68. In addition,
compare 72 and 82 for the scope of gender annotations and the shared plural.
The hidden prompts are suggestions only. Original Portuguese spelling,
punctuation, leading hyphens and unexpressed information must be respected.

## Evaluate

Use the first exported filename below or substitute the latest copy.
The three stage inputs may come from a newer run. Keep the same PDF,
trace coordinates and frozen proposal bundle. Reports use fresh paths.

```bash
export GRIFFITHS_PILOT_PROPOSALS="$pilot/proposals.json"
export GRIFFITHS_PILOT_CURRENT="$GRIFFITHS_PILOT_RECORDS"
export GRIFFITHS_PILOT_REFERENCE="$HOME/Downloads/griffiths-pilot-review.json"
python3 src/griffiths/pilot.py score --proposals "$GRIFFITHS_PILOT_PROPOSALS" \
  --reference "$GRIFFITHS_PILOT_REFERENCE" --reviewed "$GRIFFITHS_REVIEWED" \
  --segments "$GRIFFITHS_SEGMENTS" --records "$GRIFFITHS_PILOT_CURRENT" \
  --out "$pilot/evaluation-01.json"
```

- Characters compare the reviewed Phase 2 text at frozen locations,
  independently of current segmentation. The metric is exact entry
  agreement on all run strings, excluding whitespace outside runs.
- Boundaries compare Phase 3 ordered membership as [PDF page, span,
  start, exclusive end]. This is stricter than first and last anchors.
  A missing entry is a mismatch. A changed extraction layout requires
  a new crosswalk.
- Fields compare the lexical JSON projection, including Portuguese,
  lists and order, without internal addresses, status flags or numerical
  marker indices. Source references are validated separately by Phase 4.
  Score only with matching reviewed characters, segmentation and aligned
  lexical input. Others are blocked to avoid counting cascaded errors.
  The report identifies differing top-level fields. This metric is
  exact agreement per entry, not per-token precision or recall.

Each denominator is matches plus mismatches for that layer. With zero
scored rows accuracy is null. Pending, deferred and blocked counts must
accompany each result. Candidate-assisted review can introduce anchoring
bias. Seek a second reading of disputed cases. A human reference is
complete only after all 300 decisions are accepted or corrected.

## Tests

```bash
python3 -m unittest discover -s tests/griffiths -p test_pilot.py -v
```

The final reference test requires the evaluation variables above. It is
intentionally skipped when GRIFFITHS_PILOT_REFERENCE is unset. It requires
100 matches in each layer, so it fails during partial review or while
known converter errors remain. Use score for interim measurements.
