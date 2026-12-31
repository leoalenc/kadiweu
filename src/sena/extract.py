"""Build the numbered index and interlinear corpus for Sena (2025)."""
import argparse
import csv
import hashlib
import json
import re
import subprocess
import unicodedata
from collections import defaultdict, Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"
BASE = DATA / "sena"
SHA = "592d68abb2b730f3d366543efe0e05b98cc12c3e4f036613c0156077083be8ff"
FIELDS = ("form", "segmentation", "gloss", "translation", "source")
NOTES = {
    52: "iwaalo / iwaalepodi in the number table. Compare van-data-21 (#203).",
    71: "Compare the discussion of human referents and -pi on p. 66 (#204).",
    96: "See p. 83 for the proposed vowel spreading in na + gi.",
    97: "Compare plural morphology after DIM with 98 and p. 84 n. 37.",
    98: "Check whether p. 84 n. 37 on semantically bleached diminutives and pi applies to libinienigipi.",
    86: "Adaptation. Sena supplies the analysis. Check ibie versus ibinie.",
    88: "Compare t glossed EP and waji glossed PL with Sandalo (1995), pp. 51–52 (#202).",
    111: "Adnominal feminine singular. Compare 112 and the predicate in hil-data-1.",
    112: "Adnominal masculine singular. Check l-ibinie-na-gi against TBP splits (#203).",
    127: "Singular control for 128. Adnominal use.",
    128: "Plural demonstrative with default masculine and no overt gi on the modifier.",
}
PARALLEL = {16, 26, 28, 29, 30, 49, 50, 61, 63, 64, 77, 78, 101}
FOREIGN = {25, 37, 53, 55, 56, 57, 73, 74, 82, 83, 99, 129, 130, 131, 132, 133, 134}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_pdf(pdf):
    if sha(pdf.read_bytes()) != SHA:
        raise ValueError("This mapping requires the specified Sena PDF edition")
    raw = subprocess.check_output(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), "-"])
    pages = raw.decode().split("\f")
    found = {}
    # Match ordered, whitespace-independent line fingerprints within each page.
    with (BASE / "anchors.tsv").open(encoding="utf8") as f:
        cursor = defaultdict(int)
        for key, page, fingerprint in csv.reader(f, delimiter="\t"):
            p = int(page)
            lines = pages[p-1].splitlines()
            for j in range(cursor[p], len(lines)):
                if sha("".join(lines[j].split()).encode())[:20] == fingerprint:
                    found[key] = (p, lines[j].strip())
                    cursor[p] = j + 1
                    break
            else:
                raise ValueError(f"Check Poppler layout at page {p}, anchor {key}")
    return found


def norm(s):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", s).casefold().replace("ǥ", "g"))


def references():
    ud = {}
    for block in (DATA / "treebank/kbc_unicamp-ud-test.conllu").read_text(
            encoding="utf8").strip().split("\n\n"):
        meta = dict(re.findall(r"^# (\w+) = (.*)$", block, re.M))
        if meta["sent_uid"] in ud:
            raise ValueError("Duplicate UD UID")
        ud[meta["sent_uid"]] = meta["sent_id"]
    paths = [DATA / (s + ".json") for s in ("ped-gramm", "hil-data", "van-data")]
    paths.extend(sorted((DATA / "narratives/tycho/json").glob("*.json")))
    for path in paths:
        for page in json.loads(path.read_text(encoding="utf8"))["pages"]:
            for s in page["sentences"]:
                yield norm(s.get("text") or ""), dict(
                    file=path.relative_to(DATA).as_posix(), uid=s["uid"], ud_id=ud.get(s["uid"]))


def candidates(form, refs):
    words = norm(form or "")
    if not words:
        return []
    result = []
    for tokens, link in refs:
        if words == tokens:
            result.append(dict(link, match="normalized_sentence"))
        elif len(words) >= 2 and any(tokens[i:i+len(words)] == words
                                    for i in range(len(tokens)-len(words)+1)):
            result.append(dict(link, match="normalized_span"))
    return result


def clean(n, field, value):
    value = re.sub(r"^\(\d+\)\s*", "", value)
    value = re.sub(r"^\([ab]\)\s*", "", value)
    if field == "form":
        if n == 136:
            value = value.split("]")[-1]
        if n == 86:
            value = value.split("(")[0]
        if n in (30, 33, 35, 59, 100, 115):
            value = re.sub(r"(?<=\D)(14|15|16|25|39|43)\b", "", value)
    if field == "translation" and n == 33:
        value = value.replace("aluno15", "aluno")
    return " ".join(value.split())


def build(lines, refs):
    records, index = [], {}
    with (BASE / "lines.tsv").open(encoding="utf8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            n = int(row["number"])
            page, label = lines[row["anchor"]]
            if not re.match(r"^\(0?%d\)" % n, label):
                raise ValueError(f"Bad anchor for ({n})")
            entry = index.setdefault(n, dict(number=n, page=page, ids=[],
                                              note=NOTES.get(n, "")))
            if row["gloss"] == "0":
                entry["status"] = "comparative" if n in FOREIGN else "index_only"
                continue
            entry["status"] = "extracted"
            rid = f"sena-2025-{n:03d}-{len(entry['ids'])+1:02d}"
            entry["ids"].append(rid)
            raw, values = {}, {}
            for field in FIELDS:
                items = [dict(anchor=k, page=lines[k][0], text=lines[k][1])
                         for k in row[field].split("+") if k != "0"]
                raw[field] = items
                value = " ".join(clean(n, field, x["text"]) for x in items)
                values[field] = value or None
            flags = ["missing_" + k for k, v in values.items() if not v]
            if n in PARALLEL:
                flags.append("parallel_forms")
            if re.search(r"[89<>?=]|\d\d\b", " ".join(v or "" for v in values.values()
                                                        if v != values["source"])):
                flags.append("check_typography")
            if n in (86, 106, 136):
                flags.append("check_transcription")
            links = candidates(values["form"], refs) if n not in PARALLEL else []
            records.append(dict(id=rid, number=n, page=page, **values, raw=raw,
                                notes=entry["note"], flags=flags, candidates=links,
                                review="pending"))
    if sorted(index) != list(range(1, 146)):
        raise ValueError("Incomplete numbered index")
    with (BASE / "paradigms.tsv").open(encoding="utf8") as f:
        for number, *keys in csv.reader(f, delimiter="\t"):
            entry = index[int(number)]
            entry["status"] = "paradigm"
            entry["rows"] = [dict(anchor=k, page=lines[k][0], text=lines[k][1]) for k in keys]
    return records, list(index.values())


def render(records, index):
    import io
    def tsv(rows, fields):
        buf = io.StringIO(newline="")
        writer = csv.writer(buf, delimiter="\t", lineterminator="\n")
        writer.writerow(fields)
        for row in rows:
            writer.writerow(["|".join(row[k]) if isinstance(row[k], list)
                             else row[k] for k in fields])
        return buf.getvalue()
    links = [dict(id=r["id"], **c) for r in records for c in r["candidates"]]
    return {
        "paradigms.jsonl": "".join(json.dumps(x, ensure_ascii=False) + "\n"
                                   for x in index if "rows" in x),
        "examples.jsonl": "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records),
        "examples.tsv": tsv(records, ["id", "number", "page", *FIELDS, "notes", "flags", "review"]),
        "index.tsv": tsv(index, ["number", "page", "status", "ids", "note"]),
        "links.tsv": tsv(links, ["id", "match", "file", "uid", "ud_id"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output", type=Path, default=BASE / "generated")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    records, index = build(read_pdf(args.pdf), list(references()))
    outputs = render(records, index)
    if not args.check:
        args.output.mkdir(exist_ok=True, parents=True)
    for name, value in outputs.items():
        path = args.output / name
        if args.check:
            if not path.is_file() or path.read_bytes() != value.encode():
                raise SystemExit(f"Missing or outdated: {path}")
        else:
            path.write_bytes(value.encode())
    print(Counter(x["status"] for x in index), len(records), "records")
    print(Counter(c["match"] for r in records for c in r["candidates"]))


if __name__ == "__main__":
    main()
