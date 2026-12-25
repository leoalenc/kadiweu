# Inspecting Griffiths (2002)

Run from the repository root with Python 3.8 or later and a local copy of the PDF.
The inspector does not download or modify the source.

```bash
python3 -m venv /tmp/griffiths-venv
source /tmp/griffiths-venv/bin/activate
python -m pip install PyMuPDF==1.24.11
export KDDICT_PDF="$HOME/kadiweu/data/griffiths/raw/KDDict.pdf"
python src/griffiths/inspect_pdf.py "$KDDICT_PDF" -o /tmp/griffiths-audit.json
python -m unittest discover -s tests/griffiths -p 'test_inspect_pdf.py' -v
```

Adjust the source path as needed. Use a fresh output path on each run or omit
`-o` for UTF-8 JSON on stdout. Keep the PDF and reports private. Without
`KDDICT_PDF` only the synthetic test runs. The integration test targets SHA-256
`95c5b4b6c9a4f8fd09a5df6b2caefd88cd4a09856c200c4aa802325eea6aaaf0`.

## Reading the report

The 348 pages contain 640,776 PyMuPDF text trace characters including spaces.
PDF page 7 has no traced text. Counts reflect drawing operations and may
differ from reading-order text extraction. The ten font objects use WinAnsi
without ToUnicode maps. Four Sophia subsets are embedded.

Join inventory rows to fonts using the PDF object number (`xref`).
Each row gives a trace character, Unicode code point, glyph ID, total count
and distinct one-based PDF pages. Page totals include pages without text.
Ambiguous font names on a page cause an error. Glyph IDs depend on the
font and may depend on substitution for unembedded fonts. They are not
portable Unicode mappings or original PDF bytes.

| Sophia style | o (GID 81) | º (GID 130) |
|---|---:|---:|
| Bold | 8257 | 5496 |
| Regular | 6500 | 3063 |
| Bold italic | 3417 | 2449 |
| Italic | 22 | 0 |

In this edition Sophia U+00BA renders as ǥ (U+01E5). Compare the alphabet
on PDF p. 8 and `nigotaºa` on p. 140. Other visual checks include bold
italic on p. 15 and regular on p. 243. Keep ordinary o intact.

`non_sophia_ordinals` records all other U+00BA traces with up to 12
characters on either side within the span. Origins are baseline points
(x, y) in unrotated page coordinates, measured in points from the upper
left, increasing right and down. Eight occurrences belong to Portuguese
`2º`. Review `aº-ele` (9), `ºomaadotaadi` (66) and `metaºa` (227)
separately. No replacement is performed. This inventory precedes the
full layout extraction and orthographic restoration stages.

## Software compatibility

The inspection script passed all regression tests under both configurations.

| Python | PyMuPDF | MuPDF |
|---|---|---|
| 3.8.10 | 1.24.11 | 1.24.10 |
| 3.12.16 | 1.26.6 | 1.26.11 |

PyMuPDF 1.24.11 is the project's compatibility baseline.

A comparison of the complete inventories generated with both PyMuPDF versions under Python 3.12.16 yielded identical results, apart from software version metadata.

## Uppercase barred G (issue #197)

In this edition glyph 203 in BRBSILSophiaBold and BRBSILSophiaBoldItalic
renders as Ǥ (U+01E4) but extracts as š (U+0161). The rendered samples
on PDF pages 67 and 230 confirm both styles. Six bold occurrences fall
on pp. 59, 67 (two), 68 (two) and 85. Four bold italic occurrences fall
on pp. 192, 195, 206 and 230. The inspector retains the raw code points.
The normalizer checks the font, glyph ID and character together.
