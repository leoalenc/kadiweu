# Orthographic restoration of Griffiths (2002)

Phase 2 of #192, implemented for #194. Run from the repository root.
Normalization uses the Python standard library only. The raw data must
come from extract_pdf.py and identify the edition documented in encoding.md.

```bash
export GRIFFITHS_RAW="$PWD/data/griffiths/extracted/griffiths-raw.jsonl.gz"
python3 src/griffiths/normalize_orthography.py "$GRIFFITHS_RAW" \
    -o data/griffiths/normalized/griffiths-normalized.jsonl.gz \
    --report data/griffiths/reports/griffiths-restoration.json
python3 -m unittest discover -s tests/griffiths -p 'test_normalize_orthography.py' -v
```

Use new output paths. Parent directories are created automatically.
A .gz suffix selects gzip for each input or output. Retain the full
outputs locally outside version control. For the full eight-test suite,
also export KDDICT_PDF as described in extraction.md and run
`python3 -m unittest discover -s tests/griffiths -v`.

## Data contract

One record per physical PDF page in the existing griffiths.trace.v1
schema. The script checks source identity from the recorded SHA-256,
page order, font references, span order, glyph lengths and page totals.
It adds two fields to every span and recomputes them from text on each run.

| Field | Example | Use |
|---|---|---|
| text | nigotaºa | Immutable trace and glyph indexing |
| text_restored | nigotaǥa | Source orthography in NFC |
| text_project | nigotaGa | Derived spelling for computational applications |

Only U+00BA with glyph 130 in the four BRBSILSophia styles becomes
U+01E5. U+006F stays intact. Times New Roman º after a digit is an
ordinal in this edition. All other unmatched º characters stay intact
and enter the review queue. For š with GID 203 in Sophia Bold or Bold Italic the
restored spelling is Ǥ. The reviewed spelling retains case. Both barred
letters map to ASCII G in text_project, so use the other fields to recover
case. The ten additional sophia_glyph_203 events bring the total to 11,029.
Portuguese metalanguage, hyphens, spaces and font attributes remain
available unchanged. No reordering, translation or segmentation occurs.

## Audit and review

The report contains source_sha256, counts and events. Each U+00BA or restored U+0161 event
records page (one-based), order and offset (zero-based span index and
Python character index in text), xref, font, gid, original, result,
project, reason and context. NFC changes, if any, are recorded for a
whole span starting at offset zero because composition can change length.
Ordinary o is counted in aggregate. Use raw positions to locate glyphs.

```bash
python3 - <<'PY'
import json
with open("data/griffiths/reports/griffiths-restoration.json", encoding="utf-8") as f:
    audit = json.load(f)
for event in audit["events"]:
    if event["reason"] == "review":
        print(event["page"], event["order"], event["offset"], event["context"])
PY
```

| PDF page | Span | Offset | Unchanged form | Candidate only |
|---|---:|---:|---|---|
| 9 | 15 | 1203 | aº-ele | aǥ-ele |
| 66 | 215 | 4 | ºomaadotaadi | ǥomaadotaadi |
| 227 | 33 | 4 | metaºa | metaǥa |

Compare the rendered page with related entries before recording a separate
editorial decision with evidence, source location, reviewer and date.
Keep the raw trace unchanged.

## Regression baseline

348 pages, 62,232 spans, 640,776 raw characters. The report accounts for
11,019 U+00BA events across 11,008 restorations, eight ordinals and three
review cases. All 18,196 ordinary Sophia o characters survive. Zero spans
required NFC changes. The integration test compares every original field,
checks the events against the source and requires byte-identical repeated
output and audit files in the same environment.
