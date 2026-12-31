# Kadiwéu interlinear examples from Sena (2025)

This research collection supports comparison of Kadiwéu gender, number,
nominalization and agreement across published examples, the Tycho Brahe
Platform (TBP) and Universal Dependencies (UD). The release contains
**111 interlinear blocks** from 91 numbered items, plus five paradigm
excerpts. A block may be a word, a phrase, a sentence or several related
forms. All analyses and candidate matches await linguistic review.

## Explore the data

| File | Contents |
| --- | --- |
| [examples.tsv](generated/examples.tsv) | Reading view with glosses, translations, credits and review flags |
| [examples.jsonl](generated/examples.jsonl) | Structured records with source lines and page references |
| [index.tsv](generated/index.tsv) | Coverage of numbered items 1–145 |
| [paradigms.jsonl](generated/paradigms.jsonl) | Selected rows from (52), (71), (96), (97) and (98) |
| [links.tsv](generated/links.tsv) | Candidate alignments to repository exports |

For example, compare `sena-2025-111-01` and `sena-2025-112-01` on p. 93
with examples (127) and (128) on p. 97. These adnominal examples can
inform hypotheses about predicates. They do not directly attest those
predicative constructions.

## Source and citation

Sena, Ticiana Andrade de. 2025. *Morfologia nominal e gênero em Kadiwéu*.
Doctoral dissertation, Instituto de Estudos da Linguagem, Universidade
Estadual de Campinas, Campinas, Brazil.
[DOI 10.47749/T/UNICAMP.2025.1508379](https://doi.org/10.47749/T/UNICAMP.2025.1508379)
· [Unicamp catalog and PDF](https://repositorio.unicamp.br/acervo/detalhe/1508379).

Cite the dissertation with the example number and page. Retain any
underlying source attribution reported by Sena. For the extraction,
cite the [Kadiwéu treebank project](https://github.com/leoalenc/kadiweu),
the commit used and the record ID. The notes, flags and candidate links
are project annotations. They should not be attributed to Sena.

See [LICENSE](LICENSE) for the scope of CC BY-NC-SA 4.0 and the separate
status of source material. We acknowledge the Kadiwéu speakers and the
researchers whose work underlies these examples.

## Reproduce or verify

The five generated files are tracked. Reading them requires no PDF or
software installation. For verification, save the PDF outside the checkout
and set `SENA_PDF` to its path. The example below uses a local Dropbox
folder. Run the commands from the repository root with Python 3.8+ and
Poppler (`pdftotext`, tested with 25.03.0).

```sh
export SENA_PDF="$HOME/Dropbox/biblio/kadi1248/Sena_TicianaAndradeDe_D.pdf"
python3 src/sena/extract.py "$SENA_PDF" --check
python3 tests/test_sena.py
```

To intentionally regenerate the tracked outputs, omit `--check` and inspect
`git diff -- data/sena/generated/`. For a separate build, use `--output DIR`.

The original file has SHA-256
`592d68abb2b730f3d366543efe0e05b98cc12c3e4f036613c0156077083be8ff`.
The curated map requires this edition. No network, parser rules or external
Python packages are needed. Check mode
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
