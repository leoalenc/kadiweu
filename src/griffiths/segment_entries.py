#!/usr/bin/env python3
"""Segment the reviewed Kadiwéu–Portuguese section of Griffiths (2002)."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import re

SOURCE = "95c5b4b6c9a4f8fd09a5df6b2caefd88cd4a09856c200c4aa802325eea6aaaf0"
EXCEPTIONS = {(35, "-bodigi"), (47, "eǥidokee"), (93, "jayogo")}
LABEL = re.compile(r"^(?:\(ger\)\s*)?(?:comp|cont|frase|resposta|afirm|nome|fala rep|aux|con|dim|neutral|ou\s+fem|sub|subst?|vt|vi|v|adj|adv|cond|dem|pro|loc|intro|interrog|núm|conj|nom|excl|neg|quant|rel|rep|masc|fem|temp|pess|poss|ind|estát|enf|man|reg|sing)\b", re.I)


def fragments(page):
    """Retain half-open character offsets into Phase 2 reviewed spans."""
    for s in page["spans"]:
        text = s["text_reviewed"]
        g = s["glyphs"]
        if len(g) != len(text):
            raise ValueError("Unaligned span on page %d" % page["page"])
        start = None
        for i, ch in enumerate(text):
            if ch.isspace():
                continue
            x, y = g[i][1]
            if start is None or abs(y-base) > 2 or x < prev-2 or x-prev > 55:
                if start is not None:
                    yield make(start, end)
                start, base = i, y
                def make(a, b):
                    return dict(span=s["order"], offsets=[a,b], text=text[a:b],
                                x=g[a][1][0], y=g[a][1][1], font=s["font"],
                                size=s["size"], italic=s["italic"], bold=s["bold"])
            end, prev = i+1, x
        if start is not None:
            yield make(start, end)


def layout(page, furniture, mappings):
    n = page["page"]
    body, cuts = [], []
    for f in fragments(page):
        if "š" in f["text"]:
            s = page["spans"][f["span"]]
            for i, ch in enumerate(f["text"], f["offsets"][0]):
                if ch == "š" and (s["font"] != "BRBSILSophiaBold" or s["glyphs"][i][0] != 203):
                    raise ValueError("Unrecognized š mapping")
            f["source_text"] = f["text"]
            f["text"] = f["text"].replace("š","Ǥ")
            report_item = dict(page=n, span=f["span"], original=f["source_text"], reading=f["text"])
            mappings.append(report_item)
        if f["y"] > 730 and f["text"] == str(n-5):
            furniture.append(dict(f, page=n, kind="folio"))
        elif round(f["size"]) == 16:
            furniture.append(dict(f, page=n, kind="heading"))
            cuts.append(f["y"])
        else:
            body.append(f)
    lo = 0
    for band, hi in enumerate(sorted(cuts) + [float("inf")]):
        for col in (1,2):
            runs = [f for f in body if lo <= f["y"] < hi and
                    (1 if f["x"] < 314 else 2) == col]
            lines = []
            for f in sorted(runs, key=lambda r: r["y"]):
                if not lines or f["y"] - lines[-1]["y"] > 3:
                    lines.append(dict(page=n, column=col, band=band, y=f["y"], runs=[]))
                lines[-1]["runs"].append(f)
            for line in lines:
                line["runs"].sort(key=lambda r:r["x"])
                yield line
        lo = hi


def role(f, page):
    h, t = round(f["size"]), f["text"]
    if (page,t) in EXCEPTIONS and (f["x"]<77 or 318<f["x"]<326):
        return "head_exception"
    if f["font"].startswith("BRBSILSophia"):
        if h == 14:
            return "head"
        if f["italic"]:
            return "italic_form"
        return "form" if h == 12 else "related_form"
    if page == 35 and t == "-bodicetedi":
        return "form"
    if page == 66 and t == "ǥomaadotaadi":
        return "related_form"
    if (page,t) == (111,"subst masc") or (page,t) == (23,"(frase)"):
        return "label"
    if h == 10 and t.isdigit():
        return "sense_number"
    if f["italic"]:
        return "label" if LABEL.match(t) else "note"
    if f["bold"] and t.lower().startswith("port"):
        return "loan_note"
    return "gloss" if f["bold"] else "explanation"


def annotate(line):
    runs = line["runs"]
    for f in runs:
        f["role"] = role(f, line["page"])
    line["text"] = " ".join(r["text"] for r in runs)
    first = runs[0]["role"]
    line["kind"] = ("entry" if first.startswith("head") else
                    "subentry_candidate" if first in ("related_form","italic_form")
                    else "continuation")
    tags = []
    t = line["text"].lower()
    for tag, pattern in (("speaker",r"fala d[ao] (mulher|homem)"),
                         ("variant",r"variaç|alternativ"), ("synonym",r"sinôn"),
                         ("historical",r"(forma|palavra) antiga"),
                         ("reference",r"\bveja\s+(?:o paradigma|p[. ]|também)|\bp\.?\s*\d{2,}"),
                         ("general_plural",r"\(ger\)")):
        if re.search(pattern,t):
            tags.append(tag)
    if first in ("related_form","italic_form") and any(
            r["role"] == "explanation" for r in runs[1:]):
        tags.append("example_translation_candidate")
        for r in runs[1:]:
            if r["role"] == "explanation":
                r["role"] = "translation_candidate"
    line["tags"] = tags


def segment(pages, report):
    current = None
    for p in pages:
        for line in layout(p,report["furniture"], report["mappings"]):
            annotate(line)
            if line["kind"] == "entry":
                if current:
                    yield current
                head = line["runs"][0]
                current = dict(id="kbc-%03d-%04d" % (p["page"],head["span"]),
                               headword=head["text"], lines=[], flags=[])
                if head["role"] == "head_exception":
                    current["flags"].append("exception")
            if not current:
                raise ValueError("Content precedes first headword")
            if current["lines"]:
                last = current["lines"][-1]
                for key in ("page","band","column"):
                    if line[key] != last[key]:
                        current["flags"].append("cross_"+key)
                        break
            current["lines"].append(line)
    if current:
        yield current


def section(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path,"rb") as src:
        for n in range(1,176):
            p = json.loads(src.readline())
            if p["page"] != n or p["source"]["sha256"] != SOURCE:
                raise ValueError("Unexpected page or edition at %d" % n)
            if n >= 10:
                yield p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("-o","--outdir",type=Path,required=True)
    args = parser.parse_args()
    report = dict(furniture=[], mappings=[], source_sha256=SOURCE)
    entries = list(segment(section(args.source), report))
    stats = Counter()
    for e in entries:
        roles = [r["role"] for l in e["lines"] for r in l["runs"]]
        if "label" not in roles:
            e["flags"].append("check_label")
        e["subentries"] = []
        e["sense_markers"] = []
        for i, line in enumerate(e["lines"]):
            if line["kind"] == "subentry_candidate":
                e["subentries"].append(dict(start=i, form=line["runs"][0]["text"]))
            for j, run in enumerate(line["runs"]):
                if run["role"] == "sense_number":
                    e["sense_markers"].append(dict(line=i,run=j,number=int(run["text"])))
        for i, sub in enumerate(e["subentries"]):
            sub["stop"] = (e["subentries"][i+1]["start"] if i+1 < len(e["subentries"])
                           else len(e["lines"]))
        nums = [marker["number"] for marker in e["sense_markers"]]
        if nums and nums != list(range(1,len(nums)+1)):
            e["flags"].append("check_numbering")
        stats["sense_markers"] += len(nums)
        stats.update(e["flags"])
        for l in e["lines"]:
            stats[l["kind"]] += 1
            stats.update(l["tags"])
    report["counts"] = dict(stats)
    report["review"] = {e["id"]:e["flags"] for e in entries if e["flags"]}
    args.outdir.mkdir(parents=True,exist_ok=False)
    for filename, rows in (("entries.jsonl",entries),("layout.jsonl",[report])):
        with (args.outdir/filename).open("w",encoding="utf8") as out:
            for row in rows:
                print(json.dumps(row,ensure_ascii=False,separators=(",",":")),file=out)
    with (args.outdir/"review.md").open("w",encoding="utf8") as out:
        print("# Griffiths (2002) · Segmentation review\n", file=out)
        print("Provisional readings. PDF pages are one-based. Compare each block with the source before editing.\n",file=out)
        for e in entries:
            if not e["flags"]:
                continue
            print("## " + e["headword"] + " · " + e["id"] + "\n",file=out)
            print(", ".join(e["flags"]) + "\n",file=out)
            for l in e["lines"]:
                print("- p. %d, col. %d · %s" % (l["page"],l["column"],l["text"]),file=out)
            print(file=out)
    print(report["counts"])


if __name__ == "__main__":
    main()
