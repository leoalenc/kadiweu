#!/usr/bin/env python3
"""Write one unnormalized text-trace record per PDF page in drawing order."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import platform
import sys

import pymupdf as pdf

if __package__:
    from .inspect_pdf import font_index
else:
    from inspect_pdf import font_index


def page_records(source):
    data = source.read_bytes()
    provenance = dict(sha256=hashlib.sha256(data).hexdigest(),
                      python=platform.python_version(), pymupdf=pdf.VersionBind,
                      mupdf=pdf.VersionFitz)
    with pdf.open(stream=data, filetype="pdf") as doc:
        if doc.needs_pass:
            raise ValueError("A decrypted PDF is required")
        for number, page in enumerate(doc, 1):
            fonts = {}
            index = font_index(doc, page, fonts)
            spans = []
            count = 0
            for order, trace in enumerate(page.get_texttrace()):
                refs = index[trace["font"]]
                if len(refs) != 1:
                    raise ValueError("Ambiguous or missing font on page %d: %s"
                                     % (number, trace["font"]))
                chars = trace.pop("chars")
                spans.append(dict(
                    trace, order=order, xref=next(iter(refs)),
                    bold=bool(trace["flags"] & 16), italic=bool(trace["flags"] & 2),
                    text="".join(chr(c[0]) for c in chars),
                    glyphs=[[gid, origin, bbox] for _, gid, origin, bbox in chars]))
                count += len(chars)
            yield dict(schema="griffiths.trace.v1", source=provenance,
                       page=number, page_count=len(doc), rotation=page.rotation,
                       mediabox=list(page.mediabox), cropbox=list(page.cropbox),
                       fonts=[fonts[k] for k in sorted(fonts)],
                       characters=count, spans=spans)


def write_pages(source, stream):
    for record in page_records(source):
        line = json.dumps(record, ensure_ascii=False, allow_nan=False,
                          sort_keys=True, separators=(",", ":"))
        stream.write(line.encode("utf-8") + b"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", type=Path,
                        help="New .jsonl or .jsonl.gz file (default stdout)")
    args = parser.parse_args()
    target = args.output
    try:
        if target is None:
            write_pages(args.source, sys.stdout.buffer)
            return
        if not target.name.endswith((".jsonl", ".jsonl.gz")):
            parser.error("Use .jsonl or .jsonl.gz")
        target.parent.mkdir(parents=True, exist_ok=True)
        out = target.open("xb")
        try:
            with out:
                if target.suffix == ".gz":
                    with gzip.GzipFile(filename="", fileobj=out, mode="wb",
                                       compresslevel=3, mtime=0) as stream:
                        write_pages(args.source, stream)
                else:
                    write_pages(args.source, out)
        except BaseException:
            target.unlink(missing_ok=True)
            raise
    except (OSError, ValueError, RuntimeError, pdf.FileDataError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
