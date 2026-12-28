# Phase 7 — Portuguese–Kadiwéu vocabulary

The title and instructions occupy PDF 176–177. PDF 178–239 (printed
173–234) contain 62 pages of vocabulary. PDF 240 starts the appendices.
Use the reviewed trace and the audited forward dictionary. No Dropbox
client or network is needed. Run at the repository root.

```bash
export GRIFFITHS_REVIEWED="$PWD/data/griffiths/reviewed/reviewed-197.jsonl.gz"
export GRIFFITHS_READINGS="$PWD/data/griffiths/segmented/phase6/readings.jsonl"
python3 src/griffiths/reverse_vocabulary.py "$GRIFFITHS_REVIEWED" "$GRIFFITHS_READINGS" -o data/griffiths/reports/phase7
python3 -m unittest discover -s tests/griffiths -p 'test_reverse_vocabulary.py' -v
```

Use a fresh output directory. Keep generated files private. The baseline
readings SHA-256 is cdd9d7ce2f186f37ffccf32fd680c69e521c6c136ad93592bda8faac285c8a42.

The parser reads each band from left to right, top to bottom within
columns. A 13 pt Portuguese run near the margin opens an entry. Nine
indented continuations extend Portuguese phrases. Kadiwéu lines continue
the preceding entry, including across columns on PDF 232 and 236.
A typeface change inside a form does not create a space. Preserve hyphens
and split explicit semicolons. Punctuation, coordinates and half-open
span offsets remain in lines. Two leading periods on PDF 190 and 199
and a separate terminal period on PDF 231 are excluded from lookup.
Physical line breaks may still split expressions. Check against the PDF
before treating the candidate equivalents as final.

- portuguese.jsonl contains 3,530 entries with 3,514 distinct Portuguese
  strings. IDs use PDF page, first Portuguese span and character offset.
  Equivalent line indices are zero-based. Duplicate entries stay separate.
- layout.jsonl retains 24 headings and 62 folios.
- backlinks.jsonl covers 3,720 forward IDs, including 139 with no link.
  Each backlink refers to a reverse ID and zero-based equivalent position.
- report.json counts occurrences. Matching uses NFC and whitespace
  normalization only. Case, diacritics, parentheses and hyphens matter.
  Among 4,415 occurrences, 2,458 have one head only and 1,843 have one
  head plus other records containing the form. All candidates are retained.
  These counts do not establish semantic equivalence.
- review.tsv lists 114 occurrences without a unique head. There are 34
  with multiple headwords, 12 with a form in one record only, 3 with
  forms in several records only and 65 without an exact match. Resolve
  homonyms by sense and inspect spelling and segmentation before assigning
  unmatched forms. Unmatched does not imply an error in the source.
