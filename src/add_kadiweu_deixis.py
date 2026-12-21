#!/usr/bin/env python3
"""Add Deixis=Prox to Kadiwéu nG determiners (leoalenc/kadiweu#187).

Place beside kadiweu_morphology.py. Pass input and new output paths.
Only FEATS of matching DET words may change. Preserve UTF-8 line endings.
"""
import argparse
from pathlib import Path

from kadiweu_morphology import build_ng_deictic_form_map

PROX = "Deixis=Prox"
FORMS = {form for form, info in build_ng_deictic_form_map().items()
         if PROX in info["feats"].split("|")}
if not FORMS:
    raise RuntimeError("Use kadiweu_morphology.py with proximal nG features")


def matches(word):
    # Lowercase only the initial letter. Internal G is significant.
    return word[:1].lower() + word[1:] in FORMS


def update(line, lineno):
    if line.startswith("#") or not line.strip():
        return line
    body = line.rstrip("\r\n")
    cols = body.split("\t")
    if len(cols) != 10:
        raise ValueError(f"Line {lineno}: expected 10 columns")
    if not cols[0].isdigit() or cols[3] != "DET":
        return line
    candidates = [cols[1]]
    for item in cols[9].split("|"):
        key, _, value = item.partition("=")
        if key in ("StandardForm", "CorrectForm"):
            candidates.append(value)
    if not any(map(matches, candidates)):
        return line

    feats = [] if cols[5] == "_" else cols[5].split("|")
    existing = [f for f in feats if f.startswith("Deixis=")]
    if existing == [PROX]:
        return line
    if existing:
        raise ValueError(f"Line {lineno}: conflicting Deixis on {cols[1]} {existing}")
    cols[5] = "|".join(sorted(feats + [PROX], key=str.casefold))
    return "\t".join(cols) + line[len(body):]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.input.open(encoding="utf-8", newline="") as src:
        lines = src.readlines()
    try:
        result = [update(line, i) for i, line in enumerate(lines, 1)]
    except ValueError as exc:
        parser.error(str(exc))
    try:
        with args.output.open("x", encoding="utf-8", newline="") as dst:
            dst.writelines(result)
    except FileExistsError:
        parser.error(f"Output already exists: {args.output}")
    print(f"Added {PROX} to {sum(a != b for a, b in zip(lines, result))} determiners.")


if __name__ == "__main__":
    main()
