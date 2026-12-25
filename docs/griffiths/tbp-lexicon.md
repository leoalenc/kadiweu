# Phase 2A · The TBP Kadiwéu lexicon

## How to use this export

Keep the TBP uid as the entry identifier. Use a spelling key only to find
candidates. Preserve the original form, hyphen flag, grammatical labels
and Portuguese explanations alongside each candidate. Maintain a separate
link table for Griffiths and TBP identifiers when alignment begins in Phase 10.

The Tycho Brahe Platform lexicon is an evolving resource informed by
corpus work, Kadiwéu speakers and multiple contributors. Its editorial
history includes ongoing verb research. Differences from Griffiths (2002)
require investigation. Agreement can reflect shared source material.

## Snapshot and reproduction

The supplied lexicon-kadiweu.json has SHA-256
`2a2ce1f03e0ae58e70307135949cba343af0a57654e4f216cdebac6612d8f1ca`.
This identifies the bytes independently of the download date.
Use Python 3.8 or later from the repository root. Adjust the input path.

```bash
export TBP_LEXICON="$HOME/kadiweu/data/lexicon-kadiweu.json"
python3 src/griffiths/profile_tbp_lexicon.py "$TBP_LEXICON" \
  -o data/griffiths/reports/tbp-lexicon-profile.json
python3 -m unittest discover -s tests/griffiths -p test_profile_tbp_lexicon.py -v
```

Use a fresh output path or omit -o for stdout. The snapshot test expects
the counts below. Future exports should be profiled separately. No network
or third-party packages are needed. The profiler assumes the observed
array and object shapes. It reports aggregate counts without exporting
contributor profiles, individual entry IDs or lexical records.

## Structure

The root is an array of 7,360 objects in lexicon C12. Every object has
_id, uid, name and lexicon. The export contains 31 distinct top-level
fields. The JSON report lists their observed types, presence and nonempty
counts. False is a populated Boolean. Null, whitespace-only strings and
empty containers are unfilled. Nested item counts count occurrences.

| Structure | Entries with field | Interpretation |
|---|---:|---|
| definition | 6,259 | Entry-level text, sometimes including grammatical labels |
| grammar / tag | 3,815 / 3,214 | Separate grammatical descriptions and tags |
| senses | 6,464 | 7,212 objects, 7,193 with nonblank definitions |
| attributes | 3,020 | 3,158 objects, including gloss-br and gloss |
| morphemes | 818 | 2,282 objects, with optional tags and attributes |
| conjugations | 1,153 | 1,534 paradigm objects with values arrays |
| nominalParadigms | 17 | 17 objects with values arrays |
| genderVariant | 284 | F in 280 and M in 4. Interpret in context before mapping to UD |
| audio | 31 | Presence only. Media were not inspected |

There are 616 entries with multiple sense objects. The 997 nested examples
include 995 with nonblank text and 942 with a nonblank translation in at
least one language. Count those properties independently. Keep senses,
examples and translations structured. Preserve null slots in paradigms.

## Hyphens and plurals

No name starts with a literal hyphen. The startHyphen flag is true in
805 records, false in three and absent in 6,552. Among SIL-labelled
records the counts are 428, three and 4,133. Preserve the three states.
A positive flag supports displaying a leading hyphen. Silence does not
establish that a noun is freely possessible.

All 1,558 plurals values are strings. Of these, 112 contain commas and
88 begin with a hyphen. Of those 88, 85 have a true singular flag.
The three others illustrate why the singular flag cannot be inferred
from the plural alone.

| TBP name | TBP plurals | Griffiths PDF | Observation |
|---|---|---:|---|
| yacilo | -acilodi | 12 | Compare the noun -acilo. TBP cites a possessed form |
| iwoǥo | -iwokodi | 91 | The asymmetry also occurs in Griffiths |
| ixigaǥawa | -ixigaGawepodi | 92 | Griffiths prints a leading hyphen on both forms |

## Orthography and identity

| Nonblank strings | ǥ only | G only | Both | Neither |
|---|---:|---:|---:|---:|
| name | 3,102 | 81 | 1 | 4,176 |
| plurals | 0 | 793 | 0 | 765 |
| morphemes.name | 66 | 392 | 0 | 1,819 |
| conjugations.values | 3,790 | 431 | 5 | 4,720 |
| nominalParadigms.values | 11 | 19 | 1 | 16 |

The units are whole strings, including plural strings with multiple forms.
713 records pair ǥ in name with G in plurals. The mixed headword is
daǥaleeGaGa. No non-NFC strings or º were detected in the five audited
fields. Do not apply the PDF font repair to TBP data.

All 7,360 UIDs are distinct. There are 6,752 exact names, 451 of which
occur in multiple records. NFC plus case-sensitive G → ǥ yields 6,693
keys. 58 keys collect multiple original spellings. The difference of
59 names reflects group sizes. These counts do not identify duplicate
lexemes or establish a preferred citation form.

## Links and variants

Of 2,745 entries with related, 2,031 have nonempty arrays. Of 2,876
related.entry links, 2,859 resolve and 17 point to 13 distinct UUIDs absent
from this snapshot. Retain unresolved targets for later reconciliation.

Only nine of 1,255 variants arrays are populated. Five strings resolve to
UIDs. The remaining four look like forms (-ye, awii, Gen, ilaaGaco).
Preserve them as candidate strings. Only one of 1,227 variantList arrays
contains an embedded entry. Its UID resolves. Avoid counting it again.
None of the nine entries with variants has a first morpheme tagged as
the verb et, so this particular ambiguity does not affect the current
et extraction through that filter.

## Provenance and workflow

| copyright | TODO | DONE | REVIEW | EDITION | Missing status |
|---|---:|---:|---:|---:|---:|
| SIL | 3,456 | 492 | 454 | 162 | 0 |
| tycho | 1,887 | 50 | 26 | 3 | 342 |
| filomena | 412 | 42 | 9 | 1 | 0 |
| Other labels | 1 | 2 | 0 | 1 | 0 |
| Missing label | 0 | 1 | 0 | 0 | 19 |

The JSON preserves label case, including Corpus kadiwéu and corpus Kadiwéu.
Treat copyright as a recorded label. It cannot determine exact ancestry,
current authorship or permission to redistribute. Status describes workflow.
DONE does not measure fidelity to Griffiths. createdAt and createdBy occur
in 580 and 569 records respectively. modifiedAt and modifiedBy occur in
1,840 and 1,806. These fields cannot reconstruct a complete revision history.

## Repository components

- src/kadiweu_lexicon_explorer.py provides get_by_uid, related_entries
  and variants_of. Keep unmatched strings alongside its resolved results.
  Read startHyphen directly because entry_summary collapses absence and false.
- src/kadiweu_lexicon_stats.py provides meanings_signature, distinct_tags
  and analyze for comparing records sharing names. Examine grammatical
  differences before proposing any merge.
- src/extract_et_forms_from_lexicon.py provides is_et_stative_entry and
  extract. Its string variant branch treats strings as forms. Resolve
  known UIDs first if extending it to other categories or new snapshots.

No TBP entries were edited. Corpus coverage and cross-dictionary alignment
remain separate tasks.
