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

Readings adds 12 candidate decisions guarded by ID, headword and full
segment digest. A changed segment stops conversion for reassessment.
These include 10 pilot cases and two additional entries. The readings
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
`5142cc156d1257363814ee35293de75cfb18ff59fbf2d32d7f7b883ab21d8094`.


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
