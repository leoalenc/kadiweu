"""Emit one TSV row per entry. Read Phase 3 segments without changing them."""
import argparse
import csv
import sys
import json
from collections import Counter
from pathlib import Path

if __package__:
    from .parse_entries import parse, logical_roles
else:
    from parse_entries import parse, logical_roles


def inspect(entry):
    row = parse(entry, 'readings')
    runs = row['source']['runs']
    roles = [r['role'] for r in runs]
    groups = [[] for line in entry['lines']]
    for i,r in enumerate(runs):
        groups[r['line']].append(i)
    logical = roles if row['editorial'] else logical_roles(runs, roles, groups)
    flags = set()
    changes = []
    if len(groups)>1:
        flags.add('multiline')
    for i,(r,role) in enumerate(zip(runs,roles)):
        if logical[i]!=role:
            flags.add('regular_header_gloss' if logical[i]=='gloss' else 'related_gloss')
            changes.append(str(i))
        if i==0:
            continue
        prev = roles[i-1]
        wrap = runs[i-1]['line'] != r['line']
        if wrap and role=='label':
            flags.add('label_starts_line')
        if wrap and prev=='label' and logical[i]=='gloss':
            flags.add('gloss_after_label_break')
        if wrap and logical[i-1]==logical[i]=='gloss':
            flags.add('continued_gloss')
        if wrap and prev=='related_form' and role=='explanation':
            flags.add('inspect_detached_text')
        if not wrap and prev==role=='related_form' and ' ' in r['text']:
            flags.add('inspect_adjacent_forms')
        if role=='explanation' and round(r['size'])==12 and logical[i]==role:
            flags.add('inspect_other_regular_12')
    return [row['id'],entry['headword'],runs[0]['page'],len(groups),
            ','.join(sorted(flags)),','.join(changes)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('segments', type=Path)
    args = parser.parse_args()
    counts = Counter()
    writer = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')
    writer.writerow(['id','headword','pdf_page','lines','flags','changed_runs'])
    with args.segments.open(encoding='utf8') as stream:
        for line in stream:
            record = inspect(json.loads(line))
            writer.writerow(record)
            counts['entries'] += 1
            counts.update(filter(None,record[4].split(',')))
    print(json.dumps(counts,sort_keys=True),file=sys.stderr)


if __name__=='__main__':
    main()
