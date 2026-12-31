# Phase 5 candidate lexical refinements

Run `bash src/griffiths/evaluate_refinements.sh` at the repository root.
Use the same Phase 3 segments, reviewed pages and frozen proposals used to
build the pilot. Set `GRIFFITHS_SEGMENTS`, `GRIFFITHS_REVIEWED` and
`GRIFFITHS_PILOT_PROPOSALS` if their locations differ from the script defaults.
Place griffiths-pilot-assisted-v4.json under data/griffiths/reports/phase5/assisted/.
Keep all outputs local. Each run creates a fresh directory.

Without --refine the converter still emits the frozen 1.2.0 baseline.
Both optional modes emit 1.3.0 records. Validation requires --segments
for exact replay of tags, offsets and candidate decisions. The eight
previously adjudicated lexical projections take priority. The parser reads
neither the pilot reference nor the cohort. The scorer uses both.

| Mode | Targeted | Stratified | Total exact fields | Partial records out of 3,720 |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 31 | 42 | 73 | 19 |
| rules | 43 | 47 | 90 | 2 |
| readings | 50 | 50 | 100 | 0 |

The character and boundary checks each matched 100/100. This is a
development sample with assisted review. The counts measure agreement,
including deliberate editorial choices. Estimate generalization separately
on unseen entries. Keep the final 100-match gate in test_pilot.py unchanged.
Use pilot.py score for interim results. The v4 reference attaches the feminine marker to abaciǥe under
abaciǥegi. Set GRIFFITHS_PILOT_REFERENCE to the archived v3 file to
compare with the earlier reference. Reproducing older results also requires the corresponding parser revision.

## Evidence and scope

Rules attach explicit gender, diminutive and speaker markers, join split
parentheses, distinguish a possessive pronoun in a parenthesized verbal
complement, and follow an explicit ordinal in an explanation. The phrase
“forma fem significa” introduces a contrast applying to the entry in
ninioxadi and nawodigijegi. An annotation alone supplies no gloss.
Source typography and Portuguese wording remain available in source.runs.

Readings adds 30 source-specific readings guarded by ID, headword and full
segment digest. A changed segment stops conversion for reassessment.
These include 10 pilot cases and 20 additional entries. The readings
are provisional and do not count as new human adjudications.

- Reverse-index evidence (PDF pages) guides the gloss boundaries for
  anibadaaneǥegi (222), dinoomatewamigi (217), lateka(tece) (220),
  manataǥa (181), yagaagena (187), -oxilece(ta) (181) and lotiidi (210).
- Separate the usage note in iniotagodi(te) and the emphasis explanation
  in joaniǥiniaa. The latter still lacks a distinct gloss.
- The reciprocal demonstratives naǥani and niǥini share niǥiniwa.
- Preserve unnumbered senses in limeedi and nimeedi (moço), -bodigi
  (fonte da notícia, tentative) and -nigiwogo (mexer com, with sentido mau).
  Attachment to doído in ǥonitiǥa is tentative. Printed placement remains intact.

## Last four partial entries in readings mode

PDF pages count the cover. The source remains unchanged. Each reading is a
candidate interpretation. Zero partial records means structural coverage,
including an explicitly unglossed entry. It does not establish linguistic
accuracy for all 3,720 entries.

- apolicaǥanaǥademigi (28, 187). The reverse index and the reference
  under apolicaǥanaǥa support “cavaleiro” despite regular typography.
- atematikaneǥegi (29, 191). The index gives “contador”. The reference
  under -atematika gives “contador de histórias”. Keep “de histórias”
  as a qualifier of the sense across the intervening feminine form.
- joaniǥiniaa (95, 204). The entry has an explanation “dando ênfase”
  and no separate gloss. Preserve the null gloss and retain “foi esse”
  only on joaniǥinaa. This resolves the specific missing-gloss warning.
- -noǥoja (152, 159, 190, 321, 326). Join the detached hyphen to form
  -oǥojaka. Relation runs 4 and 5 record both parts. Run 6 is Portuguese
  “comer na maneira de pássaro”. The reciprocal reference on page 159
  supports the link. Preserve “comer” and “maneira de pássaro” separately.

The resulting readings.jsonl SHA-256 is
`cdd9d7ce2f186f37ffccf32fd680c69e521c6c136ad93592bda8faac285c8a42`.


## Physical lines and logical fields

Run the following command from the repository root with the Phase 3 input.
Keep the output local. Each row identifies an entry, its first PDF page,
its line count, overlapping flags and zero-based source runs reclassified
by the two layout rules.

```bash
python3 src/griffiths/audit_wrapping.py "$GRIFFITHS_SEGMENTS" > data/griffiths/reports/wrapping.tsv
```

Of 3,720 entries, 3,204 span multiple lines. A label starts a continuation
in 229 entries, a gloss follows a label across a line break in 387, and
480 contain consecutive gloss runs across lines. These counts use the
derived roles before individual readings.

- Six unnumbered entries without a recognized gloss begin their Portuguese
  material immediately after the label in regular 12 pt. Collect adjacent
  runs of that size even across lines. Stop at a different role or size.
  This covers apolicaǥanaǥademigi and atematikaneǥegi, along with
  anibadaaneǥegi, dinoomatewamigi, lateka(tece) and manataǥa.
- In 41 entries, 43 bold 11 pt runs directly follow a related form at the
  beginning of a subordinate line. Attach them to the preceding form.
  Two entries have two such pairs. The prior readings already handled
  lotiidi. This changes 40 further records, all previously complete.
- Flags beginning with inspect identify 33 entries for potential review.
  They include regular 12 pt text outside the initial slot, detached
  explanations and adjacent runs classified as Kadiwéu. These flags
  describe source patterns and can include already resolved cases.
  Do not automatically convert all such text to glosses. For example,
  check the scope of “engrandecer” under -ilecati(tece) (PDF 82).

The frozen 1.2.0 projection and source trace are unchanged. General rules
replace seven individual readings. The five additional pilot matches
are in the targeted sample. No gain in independent accuracy is inferred.

## Follow-up on the 33 flagged entries

The audit flags describe the source and persist after correction. In dictionary
order, positions 1, 3, 9, 11, 13, 15, 19, 20, 22, 25, 27, 28 and 30 received
candidate readings. That first pass changed only those 13 records. Only position 32 belongs to
the pilot, so the whole-section regression test checks all 13 changes.

- PDF 26 and 117 contain annotations split across runs.
- PDF 55, 82 and 106 pair Portuguese text with a subordinate form or
  expression. The following plural comment on 106 is a separate note.
- Reverse-index pages 215, 197, 196, 222, 236, 235, 193 and 222 support
  the gloss boundaries on pages 40, 69, 99, 111, 135, 148, 149 and 155
  respectively. The commas on 69 and 111 follow the index. All physical
  source runs keep the printed wording.
- Positions 2, 6, 14, 17, 21 and 23 were resolved below. The remaining 14 flagged readings stand.

The general rules remain unchanged. The readings projection retains
3,720 structurally complete entries, including 5,337 subordinate forms,
3,169 relations and 2,932 translated forms.

## Six editorial decisions approved on 28 December 2026

The readings projection has 4,415 senses. Entry IDs and source runs remain
unchanged. The six decisions are tested separately from the assisted pilot.

- A. -dinati(ta) has an additional unnumbered sense after sense 2.
  Keep the pomada example with sense 2. No printed numeral is supplied.
- B. eemoda retains one sense with the complete usage explanation.
- C, D and F. The single senses of japayo and malekidata and sense 2 of
  lélaǥa each have two Portuguese equivalents.
- E. liniogo keeps “fim de tempo ou espaço” in sense 2. A separate
  plural_note records the comment about the second plural. Both use
  part of run 10, which remains intact in the trace.

The optional sense field `equivalents_pt` is an ordered array of at least
two objects with `text` and `runs`. When present, use that list for lookup.
Its first item repeats `gloss_pt` for compatibility. Do not count it twice.
Absence means that equivalents have not been separately encoded. Commas
alone never trigger a split. This additive extension keeps the 1.3.0 version
label. Use the updated schema for validation.

## Selecting the Python interpreter

Run from the repository root. The script resolves python3 on PATH by
default. Interactive shell aliases do not select the interpreter for
the script. Set PYTHON to one executable name or path, without arguments.

```bash
PYTHON=python3.9 bash src/griffiths/evaluate_refinements.sh
PYTHON="$PWD/.venv/bin/python" bash src/griffiths/evaluate_refinements.sh
```

The same interpreter runs the preflight, parser, validator and scorer for
both modes. The preflight reports the version and executable and checks
Draft202012Validator before creating the results directory. If the import
fails, install the schema requirements with that same Python, for example
`python3.9 -m pip install -r src/griffiths/requirements-schema.txt`.
