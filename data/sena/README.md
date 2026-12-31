# Kadiwéu interlinear examples from Sena (2025)

Ticiana Andrade de Sena. 2025. *Morfologia nominal e gênero em Kadiwéu*.
PhD dissertation, Instituto de Estudos da Linguagem, Universidade Estadual
de Campinas, Campinas. Cite Sena and retain the individual source credits.
The author's textual choices, quoted materials and editorial notes in this
dataset have distinct provenance. This extraction does not assign a new
license to the source material.

## Build

Use Python 3.8+ and Poppler (pdftotext, tested with 25.03.0). From the
repository root, adjust the PDF location as necessary.

```sh
export SENA_PDF="$HOME/Downloads/Sena_TicianaAndradeDe_D.pdf"
python3 src/sena/extract.py "$SENA_PDF"
python3 src/sena/extract.py "$SENA_PDF" --check
python3 tests/test_sena.py
```

The original file has SHA-256
`592d68abb2b730f3d366543efe0e05b98cc12c3e4f036613c0156077083be8ff`.
The curated map requires this edition. No network, parser rules or external
Python packages are needed. Use --output DIR to write elsewhere. Check mode
compares all five files byte for byte without modifying them.

## Reading the outputs in generated/

* index.tsv covers numbers 1–145 by initial PDF page. Of these, 91 yield
  interlinear records, five have separate paradigm excerpts, 17 are
  comparative items and 32 have only an index entry. The index includes
  diagrams and lexical lists. It does not certify language for every item.
* examples.jsonl contains 111 blocks. An ID ends in a one-based block
  ordinal within an example. Blocks include words, juxtaposed paradigms,
  phrases and clauses. Counts do not represent independent sentences.
  Missing tiers are null. Translation language follows the source.
  The raw field retains selected layout lines, their PDF pages and anchors.
  Compare these with the facsimile before citing. Text extraction can
  misread quotation marks as 8/9 or angle signs. Flags are review cues.
* examples.tsv is a convenient reading view of the same records. Normalized
  fields join wrapped lines and collapse spacing. They remove item labels,
  selected footnote callouts and table annotations. No alignment between
  individual tokens and glosses is asserted. Notes are editorial.
* paradigms.jsonl preserves selected rows of (52), (71), (96)–(98).
* links.tsv gives **candidates** from the three pedagogical exports and
  five narrative JSON files under narratives/tycho/json. Comparison uses
  NFC, case folding, ǥ/G equivalence and word tokens without punctuation.
  Whole sentences and contiguous spans of at least two words are distinct.
  Parallel paradigms are skipped. A UID join supplies a UD ID where available.
  Repeated strings can have different sources. A string match alone cannot establish provenance.

At repository snapshot 578a76d the nine candidate spans include two UD
links, both for (94). No full sentence matched. All records await linguistic
review. TBP DONE applies only to constituent syntax.

## Maintaining the map

lines.tsv lists one block per row. Anchor numbers are stable keys originally
taken from one-based pdftotext -layout line numbers. Zero means absent and
+ joins multiple anchors. anchors.tsv holds the key, PDF page and first 20
hex digits of SHA-256 of the line without whitespace. Only ordered matches
on that page are accepted. This avoids silent shifts from empty lines or
footnotes. paradigms.tsv lists row anchors by example. Review a failed
fingerprint against the PDF before changing a map. Edit maps or code and
regenerate instead of editing derived files.

## Research priorities

* #203 and #204. Compare (86), (111), (112), (127) and (128). Keep
  libie- versus libinie- visible. The adnominal data do not settle clausal
  agreement. Test the vowel spreading proposal on p. 83 and the exception
  involving semantically bleached diminutives and -pi on p. 84, note 37.
  Check (52) against van-data-21 and (71) against human reference.
* #202. Compare the analysis of -t-waji in (88) with Sandalo (1995).
* leoalenc/nheengatu#36. Distinguish adnominal and predicative tests before
  changing the realization of Beautiful.
