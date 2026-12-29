# Phase 7 — Bidirectional vocabulary

Run from the repository root after installing the two review modules.
The inputs are the original Phase 6 readings, the Phase 7 extraction and
the two versioned review tables. Generated consultation TSVs are optional.
Keep all outputs private. Choose a fresh directory for every edition.

```bash
base=data/griffiths
python3 src/griffiths/link_vocabulary.py \
    "$base/segmented/phase6/readings.jsonl" \
    "$base/reports/phase7/portuguese.jsonl" \
    -o "$base/reports/consultation/linked-v1"
python3 -m unittest discover -s tests/griffiths -p 'test_link_vocabulary.py' -v
```

Check that the consultation link points to the private Dropbox folder before
using this destination. Never replace the initial Phase 7 files with the
linked edition. The script checks input hashes, verifies both review tables,
stages the files together and refuses an existing destination.

## Reading the files

- In the new `portuguese.jsonl`, each original record retains every source
  field. Removing `alignments` recovers the original JSON object. The original
  candidate lists remain available for audit. Use only `alignments` to follow
  the selected links. Key on record ID and zero-based alignment position.
  Portuguese labels can repeat, as in the two records for *ainda estava*.
- Each alignment has source `indices` into `equivalents`, a `leitura`,
  an `estado`, zero or more `revisoes` and one or more `alvos`. Each target
  refers to a Phase 6 ID. A null `ref` links the entry without asserting a
  particular sense. `s1` denotes the first sense and `r4` a form at run 4.
  An automatic match selects the unique exact headword. A proposed link is
  provisional. Only `adjudicado` marks an editorial decision. Filter by status
  for applications that require a particular level of evidence.
- In the new `backlinks.jsonl` every Phase 6 entry has an ID and a list of
  links, possibly empty. Each link records the Portuguese ID, alignment
  position, source indices, status and target reference. Unlike the initial
  extraction, this index contains only selected links. Labels, glosses and
  explanations remain in the corresponding Phase 6 entries.
- `validation.json` records counts and SHA-256 digests. The command checks
  source coverage, target existence and reciprocal links. The full snapshot
  test also reopens both files, checks hashes and tests refusal to overwrite.

## Reviewed snapshot

The 3,530 Portuguese records contain 4,415 source occurrences. Three pairs
are read together (*ainda estava*, *almoço*, *dez*). One string under
*pessoa preguiçosa* yields two readings. The 4,413 resulting readings
include 4,300 automatic matches, 108 proposals and five adjudications.
The two separate review tables retain all 109 proposed and five adjudicated
source rows. Two continuations have review rows of their own, one continuation
had an automatic match, and one proposed split adds a reading.

The single *babar* reading links to both *-awale* verbs. This yields 4,414
links in each direction. Of 3,720 forward entries, 3,533 receive at least
one selected link and 187 receive none. An empty list does not establish
that a translation is missing. The original candidate index also included
secondary occurrences that were not selected.
