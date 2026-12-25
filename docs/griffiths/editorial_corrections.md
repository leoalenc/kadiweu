# Approved editorial corrections (issue #195)

The reviewer confirmed three readings on 25 December 2026. Each fixes a
Times New Roman º (U+00BA) in a Kadiwéu form. The eight Portuguese 2º
occurrences remain unchanged. No degree sign (U+00B0) is targeted.

| PDF / print | Span | Offset | Automatic | Reviewed | Project |
|---|---:|---:|---|---|---|
| 9 / 4 | 15 | 1203 | aº-ele | aǥ-ele | aG-ele |
| 66 / 61 | 215 | 4 | ºomaadotaadi | ǥomaadotaadi | Gomaadotaadi |
| 227 / 222 | 33 | 4 | metaºa | metaǥa | metaGa |

Griffiths gives the segmented form on PDF p. 15. The plural variant on
p. 66 retains both vowels in aa. The reverse vocabulary on p. 227 also
has a correctly typeset occurrence of metaǥa. The TBP lexicon supplies
complementary evidence for all three readings (aǥele without the hyphen).
The consulted lexicon-kadiweu.json snapshot has SHA-256
`2a2ce1f03e0ae58e70307135949cba343af0a57654e4f216cdebac6612d8f1ca`.

## Reproduction

Generate the input as described in orthography.md. From the repository root:

```bash
export GRIFFITHS_NORMALIZED="$PWD/data/griffiths/normalized/griffiths-normalized.jsonl.gz"
python3 src/griffiths/apply_editorial_corrections.py "$GRIFFITHS_NORMALIZED" \
  -o data/griffiths/reviewed/griffiths-reviewed.jsonl.gz
python3 -m unittest discover -s tests/griffiths -p 'test_editorial_corrections.py' -v
```

Use a fresh output path. A .gz suffix selects gzip. Keep the output local.
Set KDDICT_PDF and GRIFFITHS_RAW as well for the full suite.

The resource in data/griffiths/resources/editorial_corrections.json records
each decision, reviewer, date and evidence. Page numbers start at one.
Span order and character offset start at zero. Each decision changes one
character at the offset. The surrounding form, font, source edition and
position must match. Unapproved, duplicate or unmatched decisions fail.
The resource targets spans whose raw and restored offsets are aligned.

The script derives text_reviewed from text_restored on every pass and
regenerates text_project from text_reviewed. It leaves text, text_restored,
glyphs and coordinates intact. To recover Phase 2, use the retained input
or remove text_reviewed and regenerate text_project from text_restored
by mapping ǥ and Ǥ to G. Apply this editorial step after each normalization.

Expected counts across 348 pages are 11,008 automatic restorations plus
three approved substitutions, yielding 11,011 reviewed ǥ, ten Ǥ, eight ordinals
and zero unresolved º. The regression compares all fields against the
expected changes and checks byte equality on a second pass.
