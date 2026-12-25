#!/usr/bin/env python3
"""Profile an unmodified TBP Kadiwéu JSON export. Python 3.8+, no dependencies."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import unicodedata as ud
from uuid import UUID


def filled(v):
    return v is not None and (bool(v.strip()) if isinstance(v, str)
                              else bool(v) if isinstance(v, (list, dict)) else True)


def label(x, key):
    return str(x.get(key, "<missing>"))


def fields(rows):
    counts = defaultdict(Counter)
    for r in rows:
        for k, v in r.items():
            counts[k]["present"] += 1
            counts[k]["filled"] += int(filled(v))
            counts[k]["type_" + type(v).__name__] += 1
    for c in counts.values():
        c["absent"] = len(rows) - c["present"]
    return dict(counts)


def spelling(values):
    c = Counter()
    for s in values:
        if not filled(s):
            continue
        c["strings"] += 1
        c["both" if "G" in s and "ǥ" in s else "G" if "G" in s else
          "ǥ" if "ǥ" in s else "neither"] += 1
        c["non_NFC"] += int(ud.normalize("NFC", s) != s)
        c["ordinal_sign"] += int("º" in s)
    return c


def uuid_like(value):
    try:
        UUID(str(value))
        return True
    except ValueError:
        return False


def profile(rows):
    if not isinstance(rows, list) or any(not isinstance(x, dict) for x in rows):
        raise ValueError("Expected an array of entry objects")
    ids = Counter(x["uid"] for x in rows if x.get("uid"))
    names = Counter(x["name"] for x in rows)
    groups = defaultdict(set)
    for name in names:
        groups[ud.normalize("NFC", name).replace("G", "ǥ")].add(name)
    sources = defaultdict(Counter)
    hyphens = defaultdict(Counter)
    for x in rows:
        src = label(x, "copyright")
        sources[src][label(x, "status")] += 1
        flag = label(x, "startHyphen")
        for bucket in ("all", "source:" + src):
            hyphens[bucket][flag] += 1
            if x.get("plurals", "").startswith("-"):
                hyphens[bucket]["plural_prefix_" + flag] += 1
    arrays = {key: [v for x in rows for v in x.get(key, [])]
              for key in ("senses", "related", "variants", "variantList", "attributes",
                          "conjugations", "nominalParadigms", "morphemes")}
    senses = arrays["senses"]
    examples = [v for s in senses for v in s.get("examples", [])]
    arrays["examples"] = examples
    links = {}
    for key, attr in (("related", "entry"), ("variants", None), ("variantList", "uid")):
        targets = [v.get(attr) if attr else (v.get("entry") or v.get("uid")) if isinstance(v, dict) else v for v in arrays[key]]
        links[key] = dict(total=len(targets), distinct_targets=len(set(targets)),
                          resolved=sum(ids[t] == 1 for t in targets),
                          unmatched_uuid=sum(not ids[t] and uuid_like(t) for t in targets),
                          distinct_unmatched_uuid=len({t for t in targets if not ids[t] and uuid_like(t)}),
                          other_strings=sum(isinstance(t,str) and not ids[t] and not uuid_like(t)
                                            for t in targets),
                          missing_value=sum(not isinstance(t,str) for t in targets),
                          ambiguous=sum(ids[t] > 1 for t in targets))
    strings = {"name": names.elements(), "plurals": [x.get("plurals") for x in rows],
               "morphemes.name": [m.get("name") for m in arrays["morphemes"]]}
    for key in ("conjugations", "nominalParadigms"):
        strings[key + ".values"] = [v for p in arrays[key] for v in p.get("values", [])]
    return dict(entries=len(rows), distinct_uids=len(ids),
                missing_uids=sum(not x.get("uid") for x in rows),
                duplicate_uids=sum(v > 1 for v in ids.values()),
                distinct_names=len(names), repeated_names=sum(v > 1 for v in names.values()),
                comparison_keys=len(groups), merged_spelling_groups=sum(len(v)>1 for v in groups.values()),
                fields=fields(rows), nested={k:dict(items=len(v), fields=fields(v))
                                           for k,v in arrays.items() if k!="variants"},
                distributions={k:Counter(label(x,k) for x in rows) for k in
                               ("lexicon","status","genderVariant","draft","markToDelete")},
                source_status=dict(sources), startHyphen=dict(hyphens),
                literal_prefix=sum(x["name"].startswith("-") for x in rows),
                mixed_name_plural=sum("ǥ" in x["name"] and "G" in x.get("plurals","") for x in rows),
                comma_plurals=sum("," in x.get("plurals","") for x in rows),
                multiple_senses=sum(len(x.get("senses",[]))>1 for x in rows),
                defined_senses=sum(filled(s.get("definition")) for s in senses),
                example_text=sum(filled(e.get("text")) for e in examples),
                example_translation=sum(any(filled(t) for t in (e.get("translations") or {}).values())
                                        for e in examples),
                links=links, spelling={k:spelling(v) for k,v in strings.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    data = args.source.read_bytes()
    result = profile(json.loads(data))
    result["sha256"] = hashlib.sha256(data).hexdigest()
    text = json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as f:
            print(text, file=f)
    else:
        print(text)
