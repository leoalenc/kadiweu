# Phase 7 review of unmatched equivalents

Run from the repository root with the audited Phase 6 and Phase 7 files.

```bash
base=data/griffiths
python3 src/griffiths/review_unmatched.py \
  "$base/segmented/phase6/readings.jsonl" \
  "$base/reports/phase7/portuguese.jsonl" \
  -o "$base/reports/phase7/unmatched-review.tsv"
```

The script checks both SHA-256 digests and requires a new output path.
Keep the rendered TSV private. The versioned table identifies each occurrence
by reverse ID and zero-based equivalent index. It covers all 65 occurrences
without candidates. The 57 proposals await review. Eight remain open.
Comparison IDs can include contrasting forms. No link is automatically accepted.
The PDF columns count pages from 1 including front matter. Appendix references
provide supplementary evidence and may show different spelling.

For *ainda estava*, *almoço* and *dez*, read the next equivalent in the same
record together with the unmatched fragment. Each pair reproduces a forward
headword after whitespace normalization. The next fragments already have
candidates of their own. For *pessoa preguiçosa*, the printed string equals
two concatenated headwords with the same gloss. Preserve the source in both
situations. Review the grouping before regenerating backlinks.

The 4,415 reverse occurrences and 4,415 forward senses count different units.
For example, *mamão* and *papaia* index one sense of *japayo*. Conversely,
*derrubar* and *fazer cair* each list both variants of a single two-sense
headword. A future alignment should permit multiple links per sense and
record which source fragments each link covers.
