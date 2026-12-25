#!/usr/bin/env python3
"""Apply approved single-character substitutions to normalized Griffiths traces."""
import argparse
from collections import Counter
from contextlib import ExitStack
import gzip
import json
from pathlib import Path

if __package__:
    from .normalize_orthography import SOURCE, encode, project
else:
    from normalize_orthography import SOURCE, encode, project

RESOURCE = Path(__file__).resolve().parents[2] / "data/griffiths/resources/editorial_corrections.json"


def decisions(path):
    data = json.loads(path.read_bytes())
    if data["source_sha256"] != SOURCE:
        raise ValueError("Wrong source edition")
    pending = {}
    for d in data["decisions"]:
        key = d["page"], d["order"], d["offset"]
        if key in pending or d["status"] != "approved" or not all(
                d[k] for k in ("reviewer", "review_date", "evidence")):
            raise ValueError("Duplicate or unapproved decision: %s" % (key,))
        old, new = d["original"], d["corrected"]
        diff = [i for i, pair in enumerate(zip(old, new)) if pair[0] != pair[1]]
        if len(old) != len(new) or len(diff) != 1:
            raise ValueError("Expected a single substitution per decision")
        pending[key] = (d, diff[0])
    return pending


def review(lines, out, pending):
    totals = Counter()
    for n, line in enumerate(lines, 1):
        p = json.loads(line)
        if (p["source"]["sha256"] != SOURCE or p["schema"] != "griffiths.trace.v1"
                or p["page"] != n or p["page_count"] != 348):
            raise ValueError("Unexpected edition or page at line %d" % n)
        totals["pages"] += 1
        for order, span in enumerate(p["spans"]):
            raw, value = span["text"], span["text_restored"]
            if span["order"] != order or len(raw) != len(value):
                raise ValueError("Unaligned span on page %d" % n)
            for key in sorted(k for k in pending if k[:2] == (n, order)):
                d, index = pending.pop(key)
                start = key[2] - index
                old = d["original"]
                if (start < 0 or span["font"] != d["font"]
                        or not raw.startswith(old, start) or not value.startswith(old, start)):
                    raise ValueError("Source mismatch at %s" % (key,))
                value = value[:start] + d["corrected"] + value[start+len(old):]
                totals["corrections"] += 1
            span["text_reviewed"] = value
            span["text_project"] = project(value)
            totals["restored_ǥ"] += span["text_restored"].count("ǥ")
            totals["reviewed_Ǥ"] += value.count("Ǥ")
            totals["reviewed_ǥ"] += value.count("ǥ")
            totals["ordinals"] += value.count("2º")
            totals["unresolved"] += value.count("º") - value.count("2º")
        out.write(encode(p))
    if pending or totals["pages"] != 348:
        raise ValueError("Incomplete trace or unmatched decisions: %s" % list(pending))
    return dict(totals)


def run(source, output, resource=RESOURCE):
    pending = decisions(resource)
    opener = gzip.open if source.suffix == ".gz" else open
    output.parent.mkdir(parents=True, exist_ok=True)
    handle = output.open("xb")
    try:
        with ExitStack() as stack:
            out = stack.enter_context(handle)
            if output.suffix == ".gz":
                out = stack.enter_context(gzip.GzipFile(filename="", mode="wb",
                    fileobj=handle, compresslevel=3, mtime=0))
            with opener(source, "rb") as lines:
                return review(lines, out, pending)
    except BaseException:
        output.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    parser.add_argument("--resource", type=Path, default=RESOURCE)
    args = parser.parse_args()
    try:
        print(json.dumps(run(args.source, args.output, args.resource), ensure_ascii=False))
    except (OSError, ValueError, KeyError, EOFError) as exc:
        parser.error(str(exc))
