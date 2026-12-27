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
| rules | 38 | 47 | 85 | 8 |
| readings | 50 | 50 | 100 | 4 |

The character and boundary checks each matched 100/100. This is a
development sample with assisted review. The counts measure agreement,
including deliberate editorial choices. Estimate generalization separately
on unseen entries. Keep the final 100-match gate in test_pilot.py unchanged.
Use pilot.py score for interim results. The v4 reference attaches the feminine marker to abaciǥe under
abaciǥegi. Set GRIFFITHS_PILOT_REFERENCE to the archived v3 file to
reproduce the earlier 74, 84 and 99 matches.

## Evidence and scope

Rules attach explicit gender, diminutive and speaker markers, join split
parentheses, distinguish a possessive pronoun in a parenthesized verbal
complement, and follow an explicit ordinal in an explanation. The phrase
“forma fem significa” introduces a contrast applying to the entry in
ninioxadi and nawodigijegi. An annotation alone supplies no gloss.
Source typography and Portuguese wording remain available in source.runs.

Readings adds 16 candidate decisions guarded by ID, headword and full
segment digest. A changed segment stops conversion for reassessment.
These include 15 pilot cases and the parallel nimeedi. The readings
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
