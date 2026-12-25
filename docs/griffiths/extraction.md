# Raw PDF extraction for issue #193

Keep the existing inspect_pdf.py beside extract_pdf.py. From the repository
root, use the same environment as the inspector (PyMuPDF 1.24.11 baseline).

```bash
export KDDICT_PDF="$HOME/kadiweu/data/griffiths/raw/KDDict.pdf"
python3 src/griffiths/extract_pdf.py "$KDDICT_PDF" \
    -o data/griffiths/extracted/griffiths-raw.jsonl.gz
python3 -m unittest discover -s tests/griffiths -v
```

Choose a new path for each run. Use .jsonl for uncompressed UTF-8 or omit
-o for plain JSONL on stdout. Keep the complete extraction outside Git.
The gzip header omits filename and time. Compare runs in the same environment.

## Reading griffiths.trace.v1

Each physical PDF page has one JSON line, including page 7 with no spans.
Page numbers are one-based. Source records contain the PDF SHA-256 and
software versions. Each page includes rotation, media and crop boxes,
font records keyed by xref, a character count and an ordered list of spans.
Order follows get_texttrace() drawing order, which may cross columns or
combine fragments. No reading order, words or entries have been inferred.

Each span retains the trace fields except chars. The zero-based order is
its list index. seqno is the PDF drawing sequence number. Size is in points.
Bold and italic derive from bits 16 and 2 of flags. Use the font name and
xref alongside these flags. Italic alone does not establish speaker gender.

Pair text[i] (Python Unicode character) with glyphs[i], a triple containing
the glyph ID, baseline origin [x,y] and bounding box [x0,y0,x1,y1].
Coordinates are PyMuPDF points in unrotated page space, measured rightward
and downward from the top left. Boxes are trace metrics, not ink outlines.
Preserve spaces and horizontal positions when reconstructing indentation.
The trace retains raw º, ordinary o and hyphens without normalization.

```python
import gzip
import json

with gzip.open("data/griffiths/extracted/griffiths-raw.jsonl.gz",
               "rt", encoding="utf-8") as stream:
    for line in stream:
        page = json.loads(line)
        if page["page"] == 140:
            for span in page["spans"]:
                if "nigotaºa" in span["text"]:
                    print(span["text"], span["font"], span["bbox"])
            break
```

For the edition identified in encoding.md, expect 348 pages, 62,232 spans
and 640,776 traced characters. The full test compares each glyph and position
with the trace and reconciles counts and page lists with the inspector.
