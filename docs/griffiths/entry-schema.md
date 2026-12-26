# Phase 4 · Griffiths (2002) Kadiwéu–Portuguese records

The JSON Schema in data/griffiths/schema/entry.schema.json uses Draft
2020-12. Version 1.0.0 describes one entry per UTF-8 JSONL line. Use
the Phase 3 output regenerated after #197. Keep source and generated
records local. Run the commands below from the repository root.

## Reproduction

```bash
python3 -m venv "$HOME/.venvs/griffiths-schema"
source "$HOME/.venvs/griffiths-schema/bin/activate"
python -m pip install -r src/griffiths/requirements-schema.txt
export GRIFFITHS_SEGMENTS="$PWD/data/griffiths/segmented/phase3-197/entries.jsonl"
out=data/griffiths/segmented/phase4
python src/griffiths/parse_entries.py "$GRIFFITHS_SEGMENTS" -o "$out/lexicon.jsonl"
python src/griffiths/validate_entries.py "$out/lexicon.jsonl" \
  --segments "$GRIFFITHS_SEGMENTS" --report "$out/validation.json"
python -m unittest discover -s tests/griffiths -p test_entry_schema.py -v
```

Choose fresh output paths for each run. Parsing needs only the standard
library. The optional full-section test needs GRIFFITHS_SEGMENTS.
The existing PDF tests also need PyMuPDF if running the entire suite.

## Identity and evidence

For example, griffiths-2002-kbc-140-0164 identifies nigotaǥa. The suffix
is the Phase 3 ID based on the one-based PDF page and zero-based first
trace span. This is stable across spelling revisions and record reordering
within the same edition and trace layout. Preserve a crosswalk if changing
the PDF or trace algorithm. Homographs such as the two -acilo entries keep
distinct IDs. Never merge by spelling.

source stores the edition SHA-256, Phase 3 ID and a SHA-256 of the segment
serialized as compact sorted UTF-8 JSON. The PDF and printed page arrays
correspond by position. The offset of five applies only to this section.
Each run preserves its source role, text, font, size, style, column, line,
span and half-open character offsets. Run references index source.runs
from zero. Join to the original reviewed trace by PDF page, span and offsets
for glyphs, literal spacing and geometry. Display strings join runs with
spaces. Reconstruct the original order from the runs rather than the order
of arrays in lexical.

## Editorial policy

- lexical stores candidate structure in source spelling and Portuguese.
  Keep complete labels, including composite abbreviations. The absence
  of a label gives an empty array. No inferred UPOS is assigned.
- forms preserves additional, related and italic forms. A second form
  is not assumed to be a plural. Explicit speaker and general plural
  notes retain their source wording and run positions.
- Sense number and marker are nullable. Under -idele the first sense is
  implicitly 1, with marker null. A genuinely unnumbered gloss has both
  values null. Numbered senses retain the printed digit run. The whole
  word port marks borrowing. The Phase 4 interpretation of porta and
  porteira under epoagi corrects a Phase 3 prefix match without changing
  the source roles.
- Examples and relations remain at entry level. They may overlap when
  a related form has a Portuguese translation. Context and sense attachment
  need adjudication. An unresolved target_id is null. No links are invented.
- segmentation_review concerns the previous boundary decisions only.
  analysis is an independent array of attributed hypotheses with evidence
  and status. It starts empty. An analysis may be added without changing
  the source or the proposed lexical transcription.
- partial indicates an explicit issue. For example, a gloss in regular
  type can remain in explanations_pt with gloss_pt null. Isolated punctuation
  stays visible through unresolved run references. candidate only means no
  such issue fired. Neither status constitutes manual approval.

## Validation and limitations

The validator checks the schema, ID uniqueness, source anchors, page
alignment, character ranges, run coverage, form and label references,
sense markers and any resolved relation targets. With --segments it also
rederives every field except analysis and requires exact correspondence
in input order. Omit that option for structurally validating subsequent
manual annotations. The validator rejects empty input and stops on the
first error. It cannot certify linguistic interpretation.

The reviewed trace yielded 3,720 IDs, 24,333 source runs and 4,410
candidate senses (1,258 explicit, one implicit, 3,151 unnumbered).
19 entries have 20 review items. Seven have no typographically distinct
gloss and 13 have detached punctuation, with one overlap. The 100-entry
Phase 5 reference sample should test semantic scope, wrapped translations,
subentry attachment, plural interpretation and link types separately.
