#!/usr/bin/env python3
"""Inventory the PDF text layer of Griffiths (2002) without rewriting it."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import platform
import re
import sys

import pymupdf as pdf


def font_index(doc, page, fonts):
    """Resolve trace names only when unique on this page."""
    index = defaultdict(set)
    for xref, ext, kind, base, _, encoding in page.get_fonts():
        name = re.sub(r"^[A-Z]{6}\+", "", base)
        index[name].add(xref)
        if xref not in fonts:
            fonts[xref] = dict(
                xref=xref, name=name, base_font=base, subtype=kind,
                encoding=encoding, embedded=ext != "n/a",
                to_unicode=doc.xref_get_key(xref, "ToUnicode")[0] != "null",
            )
    return index


def inspect(path):
    data = path.read_bytes()
    counts = defaultdict(Counter)
    fonts, pages, exceptions = {}, [], []
    with pdf.open(stream=data, filetype="pdf") as doc:
        if doc.needs_pass:
            raise ValueError("A decrypted PDF is required")
        metadata = doc.metadata
        for number, page in enumerate(doc, 1):
            index = font_index(doc, page, fonts)
            total = 0
            for span in page.get_texttrace():
                name = span["font"]
                refs = index[name]
                if len(refs) != 1:
                    raise ValueError(f"Page {number}: cannot resolve {name!r}: {refs}")
                ref = next(iter(refs))
                chars = span["chars"]
                total += len(chars)
                for i, (u, gid, origin, _) in enumerate(chars):
                    counts[ref, u, gid][number] += 1
                    if u == 0xBA and not name.startswith("BRBSILSophia"):
                        context = chars[max(0, i-12):i+13]
                        exceptions.append(dict(
                            page=number, xref=ref, gid=gid, origin=origin,
                            context="".join(chr(c[0]) for c in context)))
            pages.append(dict(page=number, characters=total))

    inventory = []
    for (ref, u, gid), freq in sorted(counts.items()):
        inventory.append(dict(
            xref=ref, codepoint=f"U+{u:04X}", character=chr(u), gid=gid,
            count=sum(freq.values()), pages=list(freq)))
    return dict(
        sha256=hashlib.sha256(data).hexdigest(), metadata=metadata,
        versions=dict(python=platform.python_version(), pymupdf=pdf.VersionBind,
                      mupdf=pdf.VersionFitz),
        page_count=len(pages), pages=pages, fonts=[fonts[k] for k in sorted(fonts)],
        character_count=sum(p["characters"] for p in pages),
        inventory=inventory, non_sophia_ordinals=exceptions)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="JSON file (default stdout)")
    args = parser.parse_args()
    try:
        result = json.dumps(inspect(args.source), ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as out:
                out.write(result)
        else:
            sys.stdout.buffer.write(result.encode("utf-8"))
    except (OSError, ValueError, RuntimeError, pdf.FileDataError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
