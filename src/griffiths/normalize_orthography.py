#!/usr/bin/env python3
"""Restore Griffiths (2002) from raw span text, keeping the trace intact."""
import argparse
from collections import Counter
from contextlib import ExitStack
import gzip
import json
from pathlib import Path
import unicodedata

SOURCE = "95c5b4b6c9a4f8fd09a5df6b2caefd88cd4a09856c200c4aa802325eea6aaaf0"
SOPHIA = {"BRBSILSophia" + suffix for suffix in ("", "Bold", "Italic", "BoldItalic")}


UPPER_FONTS = {"BRBSILSophiaBold", "BRBSILSophiaBoldItalic"}


def project(text):
    """The ASCII convention uses G for both cases of barred g."""
    return text.replace("ǥ", "G").replace("Ǥ", "G")


def normalize_span(span, page, counts, events):
    raw = span["text"]
    font = span["font"]
    glyphs = span["glyphs"]
    if len(raw) != len(glyphs):
        raise ValueError("Text/glyph mismatch at page %s span %s" % (page, span["order"]))
    counts["spans"] += 1
    counts["characters"] += len(raw)
    chars = list(raw)
    for i, ch in enumerate(raw):
        gid = glyphs[i][0]
        if ch == "o" and font in SOPHIA and gid == 81:
            counts["ordinary_o"] += 1
        if ch == "š" and font in UPPER_FONTS and gid == 203:
            reason = "sophia_glyph_203"
            chars[i] = "Ǥ"
        elif ch != "º":
            continue
        elif font in SOPHIA and gid == 130:
            reason = "sophia_glyph_130"
            chars[i] = "ǥ"
        elif font.startswith("TimesNewRoman") and i and raw[i-1].isdigit():
            reason = "ordinal"
        else:
            reason = "review"
        counts[reason] += 1
        events.append(dict(page=page, order=span["order"], offset=i, font=font,
                           xref=span["xref"], gid=gid, original=ch, result=chars[i],
                           project=project(chars[i]), reason=reason,
                           context=raw[max(i-12, 0):i+13]))
    before = "".join(chars)
    restored = unicodedata.normalize("NFC", before)
    if before != restored:
        counts["nfc_spans"] += 1
        events.append(dict(page=page, order=span["order"], offset=0, font=font,
                           xref=span["xref"], gid=[g[0] for g in glyphs],
                           original=before, result=restored, reason="nfc_span"))
    span["text_restored"] = restored
    span["text_project"] = project(restored)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       separators=(",", ":")) + "\n").encode("utf-8")


def convert(source, dest, audit):
    counts = Counter(nfc_spans=0)
    events = []
    opener = gzip.open if source.suffix == ".gz" else open
    with opener(source, "rb") as lines:
        for number, line in enumerate(lines, 1):
            p = json.loads(line)
            if (p["schema"] != "griffiths.trace.v1" or p["source"]["sha256"] != SOURCE
                    or p["page_count"] != 348 or p["page"] != number or number > 348):
                raise ValueError("Unexpected edition, schema or page at line %d" % number)
            counts["pages"] += 1
            fonts = {f["xref"]: f["name"] for f in p["fonts"]}
            start = counts["characters"]
            for order, span in enumerate(p["spans"]):
                if span["order"] != order or fonts[span["xref"]] != span["font"]:
                    raise ValueError("Bad order or font at page %d span %d" % (number, order))
                normalize_span(span, number, counts, events)
            if counts["characters"] - start != p["characters"]:
                raise ValueError("Character count mismatch on page %d" % number)
            dest.write(encode(p))
    if counts["pages"] != 348:
        raise ValueError("Incomplete extraction: expected 348 pages")
    audit.write(encode(dict(source_sha256=SOURCE, counts=counts, events=events)))
    return counts


def run(source, output, report):
    created = []
    try:
        with ExitStack() as stack:
            streams = []
            for path in (output, report):
                path.parent.mkdir(parents=True, exist_ok=True)
                stream = stack.enter_context(path.open("xb"))
                created.append(path)
                if path.suffix == ".gz":
                    stream = stack.enter_context(gzip.GzipFile(
                        filename="", mode="wb", fileobj=stream, compresslevel=3, mtime=0))
                streams.append(stream)
            return convert(source, *streams)
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path, help="New JSONL or JSONL.gz")
    parser.add_argument("--report", required=True, type=Path, help="New JSON or JSON.gz")
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.source, args.output, args.report), sort_keys=True))
    except (OSError, EOFError, ValueError, KeyError, IndexError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
