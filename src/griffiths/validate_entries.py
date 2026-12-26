#!/usr/bin/env python3
"""Check schema, run references, identifiers and optional exact Phase 3 correspondence."""
import argparse
from collections import Counter, defaultdict
from itertools import zip_longest
import json
from pathlib import Path
from jsonschema import Draft202012Validator

if __package__:
    from .parse_entries import parse
    from .nominal import enrich
else:
    from parse_entries import parse
    from nominal import enrich

SCHEMA = Path(__file__).resolve().parents[2]/"data/griffiths/schema/entry.schema.json"


def validator():
    schema = json.loads(SCHEMA.read_bytes())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def check(row, schema, original=None):
    error = next(schema.iter_errors(row), None)
    if error:
        raise ValueError("%s: %s" % (error.json_path, error.message[:180]))
    src, lex = row["source"], row["lexical"]
    runs = src["runs"]
    h = runs[0]
    anchor = "kbc-%03d-%04d" % (h["page"],h["span"])
    if row["id"] != "griffiths-2002-"+anchor or src["segment_id"] != anchor:
        raise ValueError("Identifier disagrees with the first source span")
    if lex["headword"] != h["text"] or h["role"] not in ("head","head_exception"):
        raise ValueError("Headword mismatch")
    pages = sorted({r["page"] for r in runs})
    if pages!=src["pdf_pages"] or [p-5 for p in pages]!=src["printed_pages"]:
        raise ValueError("Page mismatch")
    if any(r["end"]-r["start"] != len(r["text"]) for r in runs):
        raise ValueError("Bad character range")
    covered = {0}
    for item in lex["forms"] + lex["labels"]:
        j = item["run"]
        if j>=len(runs) or runs[j]["text"]!=item["text"]:
            raise ValueError("Invalid form or label reference")
        covered.add(j)
    for item in lex["senses"]+lex["notes"]+lex["examples"]+lex["relations"]+row["unresolved"]:
        covered.update(item["runs"])
    if covered!=set(range(len(runs))):
        raise ValueError("Unaccounted or invalid source run")
    translated = set()
    forms = {f["run"]: f for f in lex["forms"]}
    for pair in lex["examples"]:
        first, *pt = pair["runs"]
        form = forms.get(first)
        if (not form or not pt or pair["kbc"] != form["text"]
                or pair["pt"] != " ".join(runs[j]["text"] for j in pt)
                or form.get("gloss_pt") != pair["pt"] or form.get("gloss_runs") != pt):
            raise ValueError("Translation mismatch")
        translated.update(pt)
    if any(i not in translated for i,r in enumerate(runs) if r["role"]=="translation_candidate"):
        raise ValueError("Detached translation")
    if {j for j,f in forms.items() if "gloss_pt" in f} != {p["runs"][0] for p in lex["examples"]}:
        raise ValueError("Detached gloss")
    # Reconstruct the morphological projection even without the Phase 3 file.
    original_kinds = {"form":"additional","related_form":"related","italic_form":"italic"}
    projection = dict(headword=lex["headword"], examples=lex["examples"], notes=[], relations=[],
                      forms=[dict(run=i,text=r["text"],kind=original_kinds[r["role"]])
                             for i,r in enumerate(runs) if r["role"] in original_kinds
                             and any(c.isalpha() for c in r["text"])])
    enrich(projection, runs, row["id"])
    if any(lex[k]!=projection[k] for k in ("morphology","forms")):
        raise ValueError("Form or morphology mismatch")
    for sense in lex["senses"]:
        j = sense["marker"]
        if j is not None and (j not in sense["runs"] or runs[j]["role"]!="sense_number"
                              or str(sense["number"])!=runs[j]["text"]):
            raise ValueError("Sense marker mismatch")
    if original is not None:
        expected = parse(original)
        for key in expected:
            if key!="analysis" and row[key]!=expected[key]:
                raise ValueError("Mismatch with Phase 3 derivation in "+key)


def audit(lines, originals=None):
    schema = validator()
    seen, targets = set(), set()
    counts, reasons, partial = Counter(),Counter(),{}
    review_queue = {}
    headwords = defaultdict(list)
    candidates, confirmed = [], []
    pairs = zip_longest(lines, originals) if originals is not None else ((x,None) for x in lines)
    for n,(line,seg) in enumerate(pairs,1):
        try:
            if line is None or (originals is not None and seg is None):
                raise ValueError("Input lengths differ")
            r = json.loads(line)
            check(r,schema,json.loads(seg) if seg else None)
            if r["id"] in seen:
                raise ValueError("Repeated entry ID")
            seen.add(r["id"])
            for key in ("forms","labels","senses","notes","examples","relations"):
                counts[key] += len(r["lexical"][key])
            lex = r["lexical"]
            morph = lex["morphology"]
            headwords[lex["headword"]].append(r["id"])
            if morph and morph["is_noun"]:
                for form in lex["forms"]:
                    if form["kind"] in ("possible_possessed", "related"):
                        candidates.append((r["id"], form))
                for rel in lex["relations"]:
                    if rel["kind"] == "related_lexeme" and rel["status"] == "confirmed":
                        confirmed.append((rel["source_text"], rel["target_id"]))
            counts["translated_forms"] += sum("gloss_pt" in f for f in lex["forms"])
            if morph:
                if morph["is_noun"]:
                    counts["nouns"] += 1
                    counts["noun_header_%d" % len(morph["plurals"])] += 1
                    counts["noun_"+morph["plural_status"]] += 1
                counts["later_candidates"] += len(morph["later_candidates"])
                key = "noun_ger" if morph["is_noun"] else "other_ger"
                counts[key] += sum(g["marker"]=="(ger)" for g in morph["plurals"])
                if morph["review"]:
                    review_queue[r["id"]] = dict(headword=morph["headword"], flags=morph["review"])
            targets.update(x["target_id"] for x in r["lexical"]["relations"] if x["target_id"])
            counts[r["parse_status"]] += 1
            if r["unresolved"]:
                partial[r["id"]] = [u["reason"] for u in r["unresolved"]]
                reasons.update(partial[r["id"]])
        except (ValueError,KeyError,TypeError,IndexError) as exc:
            raise ValueError("Line %d: %s"%(n,exc)) from exc
    if not seen or targets-seen:
        raise ValueError("Empty inventory or unresolved target IDs")
    if any(target not in headwords.get(word, []) for word,target in confirmed):
        raise ValueError("Confirmed link points to a different headword")
    # An exact match may be a homograph or itself possessed. Expose all
    # alternatives to reviewers without automatically choosing a target.
    links = []
    for entry_id, form in candidates:
        matches = [t for t in headwords.get(form["text"], []) if t != entry_id]
        if matches:
            links.append(dict(entry=entry_id, run=form["run"], text=form["text"],
                              gloss_pt=form.get("gloss_pt"), kind=form["kind"],
                              possible_targets=matches))
    return dict(link_candidates=links, morphology_review=review_queue, entries=len(seen), counts=counts, partial=partial,
                reasons=reasons, compared_to_segments=originals is not None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path)
    parser.add_argument("--segments", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        with args.records.open(encoding="utf8") as src:
            if args.segments:
                with args.segments.open(encoding="utf8") as original:
                    result = audit(src,original)
            else:
                result = audit(src)
        if args.report:
            args.report.parent.mkdir(parents=True,exist_ok=True)
            with args.report.open("x",encoding="utf8") as out:
                print(json.dumps(result,indent=2,sort_keys=True),file=out)
        print(json.dumps(result["counts"],sort_keys=True))
    except (OSError,ValueError) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
