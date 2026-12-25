# Candidate entry boundaries in Griffiths (2002)

Phase 3 of #192 covers the Kadiwéu–Portuguese section, PDF pp. 10–175
(printed 5–170). The reverse vocabulary and appendices have other layouts.
Keep all derived files private. The standard library suffices for this stage.

## Reproduce from the repository root

```bash
export GRIFFITHS_RAW="$PWD/data/griffiths/extracted/griffiths-raw.jsonl.gz"
base=data/griffiths
export GRIFFITHS_NORMALIZED="$base/normalized/normalized-197.jsonl.gz"
export GRIFFITHS_REVIEWED="$base/reviewed/reviewed-197.jsonl.gz"
python3 src/griffiths/normalize_orthography.py "$GRIFFITHS_RAW" -o "$GRIFFITHS_NORMALIZED" --report "$base/reports/restoration-197.json"
python3 src/griffiths/apply_editorial_corrections.py "$GRIFFITHS_NORMALIZED" -o "$GRIFFITHS_REVIEWED"
python3 -m unittest discover -s tests/griffiths -p test_segment_entries.py -v
out=data/griffiths/segmented/phase3-197
python3 src/griffiths/segment_entries.py "$GRIFFITHS_REVIEWED" -o "$out"
python3 src/griffiths/preview_segments.py "$out/entries.jsonl" -o "$out/preview.html"
```

Use a fresh output directory. Open preview.html locally and select
“Revisados” for confirmed flags or “Pendentes” for unresolved warnings. The filter searches
the complete entry text. Unflagged entries still need sampling.

## Conventions and observed layout

The abbreviations are listed on PDF p. 5. Griffiths explains the entry
structure on pp. 8–9. A noun may have alternative plurals or a general
plural (ger). An initial hyphen may mark obligatory possession on a noun
or an omitted person prefix on a verb. Internal hyphens can separate
elements of a compound. Preserve all hyphens, parentheses and variant
spellings. The source distinguishes vi and vt. Port indicates Portuguese
borrowing. Griffiths describes italics for women's speech. Retain explicit
fala da mulher and fala do homem separately from typographic evidence.
Italics also occur in labels and comments. No speaker feature is inferred.

A page can restart the columns at a full-width alphabet heading. Use the
19 headings as horizontal boundaries, then read left before right in each
band. Break at x=314 points and group baselines within three points.
Separate each folio. A trace can span lines. Break on baseline change,
backward motion or a wide gap. The next headword closes the previous block.
Only loxooxegi (121) and xaanto (172) continue across columns. No entry
crossed a page in this run. A synthetic test exercises page continuation.

3,717 heads use 14-point Sophia. The three other candidates have a
matching margin and following grammatical material. They are -bodigi
(p. 35, Times), eǥidokee (47) and jayogo (93), all at about 11 points.
These and two unusual label runs are explicitly handled in the script.
12-point Sophia often supplies another form. Smaller indented forms may
be examples, synonyms or related words. The algorithm groups them as
candidate subentries. Regular Times text following such a form is a
candidate translation. These labels cannot by themselves distinguish a
paradigm member from a separate lexical relation. Meaning and scope need
manual review. A sense marker is an isolated 10-point digit run, including
the italic 1 under wetiǥa. No missing number is invented for -idele (73).

## Representations and review

entries.jsonl has one provisional entry per line. Its ID encodes the
one-based PDF page and zero-based span of the head. Keep repeated heads
separate. Each line records page, column (1 or 2), zero-based band and
baseline. Runs preserve font, bold, italic, size, origin, source span and
half-open character offsets. Join to the reviewed trace for glyph boxes
and original whitespace. Display lines join trimmed runs with spaces.
Subentry start and stop index lines with an exclusive stop. Sense markers
index lines and runs from zero. They mark boundaries without resolving
semantic scope. Tags identify probable variants, speaker notes, synonyms,
historical usage, general plurals and explicit references. References are
not automatically resolved. Parenthetical lists remain intact.

layout.jsonl contains one summary object with folios, headings, mappings,
counts and review flags. review.md lists 16 blocks for inspection. Ten
have no recognized label, three have exceptional head typography, two
span columns and one has irregular numbering. Absence of a label can be
faithful to the source. Do not infer a missing category automatically.

## Adjudications and stale input

The normalizer handles all ten uppercase Ǥ readings, including the six
in this section. Regenerate both intermediate traces starting from the
raw JSONL. The segmenter rejects older traces that still contain Sophia š.

The review resource is data/griffiths/resources/segmentation_adjudications.json.
All 16 decisions are confirmed. Original flags remain available. The report
separates adjudicated and pending IDs. A decision applies only to the same
edition, entry ID, page, headword, flag and content. entry_sha256 covers
the entire segmented entry before adding review metadata, serialized
as sorted compact UTF-8 JSON. On a content change, compare the new entry
with the PDF before accepting a new fingerprint. Missing IDs stop processing
so a changed boundary cannot silently discard a decision. An entry without
a flag has not necessarily been examined. See griffiths-phase3-adjudication.md
for editorial decisions and separate research hypotheses.

## Baseline and limitations

3,720 candidate entries, 3,708 distinct head strings, 3,529 candidate
subentry starts, 1,258 sense markers in 569 entries. Coverage tests
account for every non-whitespace trace character exactly once, including
furniture, and verify selected word boundaries and order. Counts are
regression baselines. Estimate precision and recall using the independent
100-entry sample in Phase 5. Review samples of both flagged and unflagged
blocks before fixing the Phase 4 representation.
