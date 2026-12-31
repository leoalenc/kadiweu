"""Regenerate the Beautiful agreement audit from public TBP and UD exports."""
import argparse
import csv
import io
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ("ped-gramm", "hil-data", "van-data")
FILES = [Path("data", name + ".json") for name in SOURCES]
UD = Path("data/treebank/kbc_unicamp-ud-test.conllu")
REPORT = ROOT / "data/reports/nominal-predication/beautiful-agreement.tsv"
BASE = "b470962bdcce937c9014e5aedf89d3c41937d7cb"
FIELDS = """TBP_position UD_id UID TBP_status TBP_text Portuguese TBP_subject
TBP_predicate TBP_part_of_speech TBP_splits UD_role Subject Subject_features
Predicate Predicate_features Number Gender Commit""".split()


def revision():
    """Preserve the original audit revision while the four inputs are identical."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True,
                                       stderr=subprocess.DEVNULL).strip()
    try:
        paths = [str(p) for p in FILES + [UD]]
        if git("status", "--porcelain", "--", *paths):
            return git("rev-parse", "HEAD")[:7] + "-dirty"
        head = git("log", "-1", "--format=%H", "--", *paths)[:7]
        try:
            if not git("diff", "--name-only", BASE, "HEAD", "--", *paths):
                return BASE[:7]
        except subprocess.CalledProcessError:
            pass  # Shallow clone without the original audit revision.
        return head
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def index_ud(text):
    index = {}
    for block in re.split(r"\n\s*\n", text.strip()):
        if not block:
            continue
        meta = dict(re.findall(r"^# (\w+) = (.*)$", block, re.M))
        uid = meta.get("sent_uid", "").strip()
        if not uid or uid in index or not meta.get("sent_id"):
            raise ValueError("Missing or duplicate UD identifier: " + repr(meta))
        words = []
        for line in block.splitlines():
            if line.startswith("#"):
                continue
            cols = line.split("\t")
            if len(cols) != 10:
                raise ValueError("Invalid CoNLL-U row in " + uid)
            if cols[0].isdigit():  # Exclude multiword ranges and empty nodes.
                words.append(cols)
        index[uid] = meta["sent_id"], words
    return index


def compare(subject, predicate, key):
    values = [dict(part.split("=", 1) for part in features.split("|")
                   if "=" in part).get(key) for features in (subject, predicate)]
    if not all(values):
        return "NA"
    if any("," in v for v in values):
        return "mixed"
    return "match" if values[0] == values[1] else "different"


def family(form):
    return "binien" in form.casefold()


def span(struct, label):
    return " / ".join(
        " ".join(t["v"] for t in struct["tokens"] if c["i"] <= t["p"] <= c["f"])
        for c in struct.get("chunks") or [] if c["t"] == label)


def rows(name, document, index, seen, commit):
    sentences = (s for page in document["pages"] for s in page["sentences"])
    for number, sent in enumerate(sentences, 1):
        uid = sent["uid"]
        if not uid or uid in seen:
            raise ValueError("Missing or duplicate TBP UID: " + str(uid))
        seen.add(uid)
        struct = sent.get("struct") or {}
        hits = [t for t in struct.get("tokens", []) if family(t["v"])]
        sid, words = index.get(uid, ("", []))
        candidates = [w for w in words if family(w[1])]
        if not hits:
            if candidates or family(sent.get("text") or ""):
                raise ValueError("Missing TBP target token: " + uid)
            continue
        if candidates and len(candidates) != len(hits):
            raise ValueError("Ambiguous target count: " + uid)
        for token in hits:
            matches = candidates
            if len(hits) > 1 and candidates:
                matches = [w for w in candidates if w[0] == str(token["p"])
                           and w[1].casefold() == token["v"].casefold()]
                if len(matches) != 1:
                    raise ValueError("Ambiguous target position: " + uid)
            pred = matches[0] if matches else [""] * 10
            subjects = [w for w in words if w[6] == pred[0] and w[7] == "nsubj"]
            if len(subjects) > 1:
                raise ValueError("Multiple direct subjects: " + uid)
            sub = subjects[0] if subjects else [""] * 10
            splits = " ".join("{}/{}".format(m.get("v", ""), m.get("t"))
                              for m in token.get("splits") or [])
            yield [f"{name}-{number}", sid, uid, sent.get("status"), sent["text"],
                   (sent.get("translations") or {}).get("pt-br"),
                   span(struct, "NP-SBJ"), span(struct, "NP-PRD"), token.get("t"),
                   splits, pred[7], sub[1], sub[5], pred[1], pred[5],
                   compare(sub[5], pred[5], "Number"),
                   compare(sub[5], pred[5], "Gender"), commit]


def generate():
    index = index_ud((ROOT / UD).read_text(encoding="utf-8"))
    seen = set()
    result = []
    commit = revision()
    for path in FILES:
        doc = json.loads((ROOT / path).read_text(encoding="utf-8"))
        result.extend(rows(path.stem, doc, index, seen, commit))
    if not result:
        raise ValueError("No Beautiful tokens found")
    for uid in index.keys() - seen:
        if any(family(w[1]) for w in index[uid][1]):
            print("UD target without TBP sentence:", uid, file=sys.stderr)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=REPORT)
    cli.add_argument("--check", action="store_true", help="compare without writing")
    args = cli.parse_args()
    result = generate()
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, delimiter="\t", lineterminator="\r\n")
    writer.writerow(FIELDS)
    writer.writerows(result)
    data = buf.getvalue().encode("utf-8")
    print("TBP tokens", len(result), "UD tokens", sum(bool(r[13]) for r in result),
          "direct subjects", sum(bool(r[11]) for r in result))
    for i in (15, 16):
        print(FIELDS[i], dict(Counter(r[i] for r in result)))
    for r in result:
        for i, label in [(9, "missing splits"), (1, "missing UD sentence"),
                         (13, "missing UD token")]:
            if not r[i] and (i != 13 or r[1]):
                print(r[0], label)
    if args.check:
        if not args.output.is_file() or args.output.read_bytes() != data:
            raise SystemExit("Missing or outdated report: " + str(args.output))
        print("Report matches", args.output)
    else:
        args.output.parent.mkdir(exist_ok=True, parents=True)
        args.output.write_bytes(data)


if __name__ == "__main__":
    main()
