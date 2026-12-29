# Phase 7 on two notebooks

Use Git for code and the editorial tables. Keep the dictionary in private Dropbox.
From the repository root on one notebook with the Phase 3 and 7 inputs connected, run

```bash
python3 src/griffiths/build_linked_v2.py --build
```

This requires the schema dependencies, segmented/phase3-197/entries.jsonl and
reports/phase7/portuguese.jsonl under data/griffiths. The builder validates
every new reading against its segment and checks a pinned manifest before
publishing. It leaves audit-v4 and linked-v1 alone. Existing editions are
verified even with --build. Use -o with a fresh directory outside Dropbox
for an independent rebuild.

After synchronization on either machine, run

```bash
git pull --ff-only origin main
source src/griffiths/environment.sh
python3 src/griffiths/build_linked_v2.py
ls "$GRIFFITHS_LINKED_V2"
```

Verification requires only Python 3.8+ and the synchronized directory
~/Dropbox/kadiweu-private/griffiths/consultation/linked-v2. If verification
fails, check Dropbox status and wait for the six files. Preserve any
conflicting copies. The manifest and five output hashes identify the release.

The Bash helper preserves readable overrides and reports unavailable local
test inputs. Set KDDICT_PDF or GRIFFITHS_NORMALIZED before sourcing if the
PDF or the post-#197 normalization has a different name. The historical
pilot uses Phase 4 v1.2 and the assisted v4 reference. GRIFFITHS_READINGS
continues to identify Phase 6. Use "$GRIFFITHS_LINKED_V2/readings.jsonl"
for the corrected edition. Run python3 -m unittest discover -s tests/griffiths -v
for regression testing. Optional historical tests can skip on a consultation-only machine.

## Editorial scope

- readings.jsonl separates apakanigo from its plural apakaxedi in the
  shared header run. The gloss remains “ema”.
- cross_references.jsonl records the editorial reading of otota, run 3.
  The printed -o(te) on PDF page 166 remains in the source. The paradigm
  on PDF page 331 supports -o(ta). This adds no Portuguese equivalent.
- portuguese.jsonl keeps all direct alvos, including both verbs under babar.
  editorial_targets and the reciprocal editorial_links in backlinks.jsonl
  record two additional associations. For bagre the source is ǥapiloǥo
  (r5 under walokeni), provisionally associated with ǥapiiloǥo. For algodão
  the possible variant gotamoǥo points to ǥotamoǥo, which lists a plural.
- validation.json counts 187 entries without direct links. unlinked.tsv
  lists the 185 with neither kind of link. The original audit columns
  preserve earlier decisions. situacao_v2 records subsequent corrections.
  A missing backlink alone does not establish a missing sense.
