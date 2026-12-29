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
    from .nominal import enrich, merged_header
    from .lexical_adjudications import DECISIONS
else:
    from parse_entries import parse
    from nominal import enrich, merged_header
    from lexical_adjudications import DECISIONS

SCHEMA = Path(__file__).resolve().parents[2]/"data/griffiths/schema/entry.schema.json"


def validator():
    schema = json.loads(SCHEMA.read_bytes())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def replay_reviewed(row):
    """Rebuild the eight reviewed projections from their trace if no segments supplied.

    These headers have no tag-dependent variant/synonym/reference relations.
    Use --segments for exact source, tag and digest verification.
    """
    src = row["source"]
    lines = []
    for run in src["runs"]:
        if run["line"] == len(lines):
            lines.append(dict(page=run["page"],column=run["column"],tags=[],runs=[]))
        if run["line"] != len(lines)-1:
            raise ValueError("Unexpected source line order")
        item = {k:run[k] for k in ("text","span","font","role","bold","italic","size")}
        lines[-1]["runs"].append(dict(item,offsets=[run["start"],run["end"]]))
    return parse(dict(id=src["segment_id"], headword=src["runs"][0]["text"],
                      lines=lines, review=row["segmentation_review"]))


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
    merged = merged_header(runs)
    morph = lex.get("morphology")
    if morph and morph["is_noun"] and morph["headword"] != lex["headword"]:
        raise ValueError("Nominal headwords disagree")
    if lex["headword"] != (merged[0] if merged else h["text"]) or h["role"] not in ("head","head_exception"):
        raise ValueError("Headword mismatch")
    pages = sorted({r["page"] for r in runs})
    if pages!=src["pdf_pages"] or [p-5 for p in pages]!=src["printed_pages"]:
        raise ValueError("Page mismatch")
    if any(r["end"]-r["start"] != len(r["text"]) for r in runs):
        raise ValueError("Bad character range")
    reviewed = row["id"] in DECISIONS
    refined = row["schema_version"] == "1.3.0"
    if refined != ("refinement" in row) or (refined and original is None):
        raise ValueError("Refined records require refinement mode and --segments")
    expected = parse(original, row.get("refinement")) if original is not None else None
    if refined:
        for key in expected:
            if row[key] != expected[key]:
                raise ValueError("Refinement mismatch in "+key)
    elif reviewed:
        reference = expected or replay_reviewed(row)
        for key in ("lexical","editorial"):
            if row[key] != reference[key]:
                raise ValueError("Adjudication mismatch in "+key)
        if row["analysis"][:len(reference["analysis"])] != reference["analysis"]:
            raise ValueError("Reviewed analysis mismatch")
    elif row["editorial"] or lex["explanations_pt"] or "gender" in lex:
        raise ValueError("Unregistered entry-level adjudication")
    covered = {0}
    for item in lex["forms"] + lex["labels"]:
        j = item["run"]
        if j>=len(runs):
            raise ValueError("Invalid run index")
        valid = {runs[j]["text"]}
        if j == 0 and merged:
            if item.get("kind") != "plural":
                raise ValueError("Invalid shared head run")
            valid = {merged[1]}
        if refined and j+1<len(runs) and item in lex["forms"]:
            if runs[j+1]["text"]==")":
                valid.add(runs[j]["text"]+")")
            if runs[j]["text"]=="-" and runs[j+1]["role"]=="related_form":
                valid.add("-"+runs[j+1]["text"])
        if item["text"] not in valid:
            raise ValueError("Invalid form or label reference")
        covered.add(j)
    for form in lex["forms"]:
        covered.update(form.get("gloss_runs",[]))
        covered.update(form.get("annotation_pt",{}).get("runs",[]))
        for note in form.get("usage_notes_pt",[]):
            covered.update(note["runs"])
    for record in row["editorial"]:
        covered.update(record.get("runs",[]))
    local = [r for r in lex["relations"] if "source_entry_id" not in r]
    if len(local) != len(lex["relations"]) and not reviewed:
        raise ValueError("Unregistered cross-entry reassignment")
    for item in lex["senses"]+lex["notes"]+lex["examples"]+local+lex["explanations_pt"]+row["unresolved"]:
        covered.update(item["runs"])
    if covered!=set(range(len(runs))):
        raise ValueError("Unaccounted or invalid source run")
    if len({p["runs"][0] for p in lex["examples"]}) != len(lex["examples"]):
        raise ValueError("Duplicate translation pair")
    translated = set()
    forms = {f["run"]: f for f in lex["forms"]}
    for pair in lex["examples"]:
        first, *pt = pair["runs"]
        form = forms.get(first)
        if (not form or not pt or pair["kbc"] != form["text"]
                or (pair["pt"] != " ".join(runs[j]["text"] for j in pt)
                    and not (refined and form.get("usage_notes_pt")
                             and runs[pt[0]]["text"].startswith(pair["pt"]+"  (")))
                or form.get("gloss_pt") != pair["pt"] or form.get("gloss_runs") != pt):
            raise ValueError("Translation mismatch")
        translated.update(pt)
    if not reviewed and not refined:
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
    if expected is not None:
        for key in expected:
            if key!="analysis" and row[key]!=expected[key]:
                raise ValueError("Mismatch with Phase 3 derivation in "+key)


def audit(lines, originals=None):
    schema = validator()
    seen, targets = set(), set()
    counts, reasons, partial = Counter(),Counter(),{}
    review_queue = {}
    moved, received = set(), set()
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
            for action in r["editorial"]:
                if "reassigned_to" in action:
                    moved.add((r["id"],action["reassigned_to"],tuple(action["runs"])))
            for rel in lex["relations"]:
                if rel["status"] == "confirmed" and rel["target_id"]:
                    confirmed.append((rel["source_text"],rel["target_id"]))
                if "source_entry_id" in rel:
                    received.add((rel["source_entry_id"],r["id"],tuple(rel["runs"])))
                    counts["confirmed_translations"] += 1
            for form in lex["forms"]:
                counts["usage_notes"] += len(form.get("usage_notes_pt",[]))
                if "gloss_pt" in form:
                    key = "confirmed_translations" if form.get("status")=="confirmed" else "candidate_translations"
                    counts[key] += 1
            counts["entry_explanations"] += len(lex["explanations_pt"])
            counts["adjudicated_entries"] += bool(r["editorial"])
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
    if moved != received:
        raise ValueError("Missing source or destination of reassigned reference")
    counts["translated_forms"] = counts["candidate_translations"] + counts["confirmed_translations"]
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
    counts.setdefault("partial", 0)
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
