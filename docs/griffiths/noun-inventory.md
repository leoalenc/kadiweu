# Griffiths (2002) nominal inventory

Run `python3 inventory_nouns.py /path/to/lexicon.jsonl` in a fresh directory. The script writes nouns.tsv and markers.tsv in the current directory, replacing existing copies. Input SHA-256 below.

The 3,720 Phase 4 records include 1,825 with a standalone subst label, including niwai (mixed label). Count entries, including homonyms, once each. Printed pages here equal PDF pages minus five. The source_text column joins source runs with spaces for inspection. Use the original JSONL for exact typography.

| Header plural groups | Entries | With (ger) | Including later candidates (entries) |
|---|---:|---:|---:|
| 0 | 375 | 0 | 375 |
| 1 | 1334 | 2 | 1320 |
| 2 | 116 | 65 | 130 |

Header forms are separated at spaces and commas before the noun label. One proposed repair splits apakanigo apakaxedi (PDF 27). Other multiword heads are retained. Keep parenthetical material and slash variants together. Counting the slash alternatives separately yields 115 two-form headers and one three-form header. The scope of (ger) over that pair needs review. The ger_form column preserves the preceding group even for a split marker or a marker fused to a label. Blank means unmarked. The five additional markers in markers.tsv are adjectival.

Fourteen later candidates come from explicit notes (7 historical, 4 variants and 3 alternatives). Check their attachment before accepting them. Portuguese comments on senses may further restrict interchangeability. Zero additional header forms says nothing by itself about number. Filter note for source statements and flags for review. The review flags are heuristic. No inferred forms, translations or edits to Phase 4.
8c4f212a0f7c2cfb4298216a09dd0de1be15e8bfe3449223052d0035909e04b6  ../phase4/lexicon.jsonl
