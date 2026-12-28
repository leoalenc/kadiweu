#!/usr/bin/env python3
"""Derive candidate lexical records from Phase 3 JSONL. No translation or POS inference."""
import argparse
import hashlib
import json
from pathlib import Path
import re

if __package__:
    from .normalize_orthography import SOURCE
    from .nominal import enrich
    from .lexical_adjudications import apply, DECISIONS
else:
    from normalize_orthography import SOURCE
    from nominal import enrich
    from lexical_adjudications import apply, DECISIONS


def digest(obj):
    data = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf8")).hexdigest()


def logical_roles(runs, roles, groups):
    """Adjust the derived roles only. Preserve physical lines and PDF roles."""
    result = roles.copy()
    # An unnumbered initial gloss may be regular 12 pt. Stop before an
    # explanation in smaller type or any intervening grammatical material.
    if "label" in roles and "sense_number" not in roles and "gloss" not in roles:
        j = roles.index("label") + 1
        while j < len(runs) and roles[j] == "label":
            j += 1
        while (j < len(runs) and roles[j] == "explanation"
               and round(runs[j]["size"]) == 12 and not runs[j]["italic"]):
            result[j] = "gloss"
            j += 1

    # A smaller bold gloss beside a subordinate form belongs to that form.
    for ids in groups:
        if len(ids) < 2:
            continue
        i, j = ids[:2]
        if (roles[i] == "related_form" and roles[j] == "gloss"
                and runs[j]["bold"] and round(runs[j]["size"]) == 11
                and "gloss" in roles[:i]):
            result[j] = "translation_candidate"
    return result


def parse(entry, refinement=None):
    runs, groups, roles = [], [], []
    for n, line in enumerate(entry["lines"]):
        group = []
        for r in line["runs"]:
            a,b = r["offsets"]
            group.append(len(runs))
            runs.append(dict(page=line["page"], column=line["column"], line=n,
                             start=a, end=b, **{k:r[k] for k in
                             ("span","text","role","font","size","bold","italic")}))
            role = r["role"]
            if role == "loan_note" and not re.match(r"^port\b",r["text"],re.I):
                role = "gloss"
            roles.append(role)
        groups.append(group)
    if refinement and "griffiths-2002-"+entry["id"] not in DECISIONS:
        roles = logical_roles(runs, roles, groups)
    pages = sorted({r["page"] for r in runs})
    source = dict(pdf_sha256=SOURCE, segment_sha256=digest(entry), segment_id=entry["id"],
                  pdf_pages=pages, printed_pages=[p-5 for p in pages], runs=runs)
    lex = dict(headword=entry["headword"], forms=[], labels=[], senses=[],
               examples=[], relations=[], notes=[])
    problems = []
    used = {0}

    def text(ids):
        return " ".join(runs[j]["text"] for j in ids)

    def uncertain(reason, ids):
        problems.append(dict(reason=reason,runs=ids))
        used.update(ids)

    def relation(kind, ids):
        lex["relations"].append(dict(kind=kind,source_text=text(ids),runs=ids,
                                     target_id=None,status="candidate"))
        used.update(ids)

    for n, ids in enumerate(groups):
        tags = entry["lines"][n]["tags"]
        for tag in tags:
            if tag in ("synonym","variant","reference"):
                relation(tag,ids)
        for j in ids:
            role, word = roles[j], runs[j]["text"]
            if role == "label":
                lex["labels"].append(dict(text=word,run=j))
            elif role in ("form","related_form","italic_form") and any(c.isalpha() for c in word):
                kind = {"form":"additional","related_form":"related","italic_form":"italic"}[role]
                lex["forms"].append(dict(text=word,run=j,kind=kind))
            elif role in ("note","loan_note"):
                kind = "loan" if role=="loan_note" else next(
                    (t for t in tags if t in ("speaker","historical","general_plural")), "note")
                lex["notes"].append(dict(kind=kind,text=word,runs=[j]))
            else:
                continue
            used.add(j)
        first = ids[0]
        if roles[first] in ("related_form","italic_form") or (roles[first]=="form" and "label" not in [roles[j] for j in ids] and "gloss" in roles[:first]):
            pt = [j for j in ids[1:] if roles[j] in ("translation_candidate","explanation")]
            if pt:
                # Keep wrapped translations together, stopping at the next form or label.
                for following in groups[n+1:]:
                    if not all(roles[j]=="explanation" for j in following):
                        break
                    pt.extend(following)
                lex["examples"].append(dict(kbc=text([first]),pt=text(pt),
                                            runs=[first]+pt,status="candidate"))
                used.update(pt)
            if "synonym" not in tags and "variant" not in tags and roles[first]=="related_form":
                relation("related_form",[first])

    markers = [i for i,r in enumerate(roles) if r=="sense_number"]
    bounds = [0]+markers+[len(runs)]
    for start, stop in zip(bounds,bounds[1:]):
        marker = start if start in markers else None
        gloss = [i for i in range(start,stop) if roles[i]=="gloss"]
        explanations = [i for i in range(start,stop) if roles[i]=="explanation" and i not in used]
        if not gloss and marker is None and (markers or not explanations):
            continue
        if marker is not None:
            number, mode = int(runs[start]["text"]), "explicit"
        elif markers and (entry.get("review") or {}).get("decision")=="source_numbering_irregularity":
            number, mode = 1, "implicit"
        else:
            number, mode = None, "unnumbered"
        indices = sorted(gloss+explanations+([] if marker is None else [marker]))
        if not gloss:
            uncertain("no_distinct_gloss",indices)
        lex["senses"].append(dict(number=number,numbering=mode,marker=marker,
            gloss_pt=text(gloss) or None,explanations_pt=[text(explanations)] if explanations else [],
            runs=indices))
        used.update(indices)
    for i in sorted(set(range(len(runs)))-used):
        uncertain("unassigned_run",[i])
    review = entry.get("review")
    if review:
        review = {k:review.get(k) for k in ("status","decision","reviewer","date")}
        if review["status"]=="pending":
            uncertain("pending_segmentation",[0])
    if not lex["senses"]:
        uncertain("no_sense_identified",[0])
    identifier = "griffiths-2002-"+entry["id"]
    reviewed = {x["run"] for x in DECISIONS.get(identifier, {}).get("forms", [])}
    enrich(lex, runs, identifier, reviewed)
    row = dict(schema_version="1.2.0", id=identifier, source=source,
                lexical=lex, segmentation_review=review, analysis=[], unresolved=problems,
                parse_status="partial" if problems else "candidate")

    apply(row)
    if refinement:
        if __package__:
            from .refine_fields import refine
        else:
            from refine_fields import refine
        return refine(row, readings=refinement=="readings")
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("segments",type=Path)
    parser.add_argument("-o","--output",required=True,type=Path)
    parser.add_argument("--refine", choices=("rules","readings"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.segments.open(encoding="utf8") as src:
        stream = args.output.open("x",encoding="utf8")
        try:
            with stream:
                for line in src:
                    print(json.dumps(parse(json.loads(line), args.refine),ensure_ascii=False,
                                     separators=(",",":"),allow_nan=False),file=stream)
        except BaseException:
            args.output.unlink(missing_ok=True)
            raise


if __name__=="__main__":
    main()
