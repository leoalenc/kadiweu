"""Build once on the primary notebook or verify the synchronized Phase 7 edition."""
import argparse
import csv
import json
from pathlib import Path
import tempfile

import audit_unlinked as audit
import link_vocabulary as links

BASE = audit.RESOURCE.parents[1]
SHARED = Path.home()/'Dropbox/kadiweu-private/griffiths/consultation'
OUT = SHARED/'linked-v2'
SEG = BASE/'segmented/phase3-197/entries.jsonl'
PT = BASE/'reports/phase7/portuguese.jsonl'
RULES = audit.RESOURCE.with_name('phase7_editorial_links.tsv')
FORWARD = 'fd11ed1c6323fca32a3c6cfe1022fd272c471fe1930975224574ecb9a35d42c4'
MANIFEST = '71d2fb31b3f7abf3b2e37dfec20d537370ef0d1bc4ba03289ab554262cd30657'
PREFIX = 'griffiths-2002-kbc-'
OTOTA = PREFIX+'166-0137'
EMA = PREFIX+'027-0123'


def correction(entries):
    printed, target = PREFIX+'165-0215', PREFIX+'165-0088'
    for key, word in [(OTOTA, 'otota'), (printed, '-o(te)'), (target, '-o(ta)')]:
        links.check(entries[key]['headword'] == word, 'Unexpected headword '+key)
    relation, = [r for r in entries[OTOTA]['relations'] if r['runs'] == [3]]
    links.check(relation['source_text'] == '-o(te)' and
                relation['target_id'] is None, 'Unexpected otota reference')
    return dict(source_id=OTOTA, runs=[3], printed='-o(te)', printed_headword_id=printed,
                target_id=target, reading='-o(ta)', status='editorial', pdf=[166, 331],
                note_pt='O paradigma de -o(ta) inclui otota “eles chegam”. '
                        'O lema -o(te) significa “ficar num lugar” (temporário).')


def table(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def annotate(forward, pt, back):
    rows = list(audit.audit(forward, pt, back, table(audit.RESOURCE)))
    rules = table(RULES)
    audit.enrich(rows, forward, pt, rules)
    rev = {r['id']: r for r in pt}
    index = {r['id']: r for r in back}
    for rule in rules:
        i, dest = int(rule['indice']), rule['id_destino']
        group = rev[rule['id_pt']]['alignments'][i]
        evidence = dict(relation=rule['relacao'], source_id=rule['id_origem'],
                        source_ref=rule['ref_origem'])
        group.setdefault('editorial_targets', []).append(dict(evidence, id=dest))
        index[dest]['editorial_links'] = [dict(evidence, id=rule['id_pt'], alignment=i)]
    remaining = []
    for row in rows:
        if 'editorial_links' in index[row['id']]:
            continue
        row['situacao_v2'] = {EMA:'singular e plural separados',
                              OTOTA:'remissão corrigida em cross_references.jsonl'}.get(row['id'], '')
        remaining.append(row)
    links.check(len(remaining) == 185 and len(rules) == 2, 'Unexpected editorial coverage')
    return remaining


def write(path, rows):
    with path.open('x', encoding='utf8') as f:
        for r in rows:
            print(json.dumps(r, ensure_ascii=False, allow_nan=False, separators=(',', ':')), file=f)


def generate(stage):
    from parse_entries import parse
    from validate_entries import audit as validate
    resources = [links.missing.TABLE, links.forms.DECISIONS, audit.RESOURCE, RULES, SEG, PT]
    inputs = {p.name:links.digest(p) for p in resources}
    path = stage/'readings.jsonl'
    with SEG.open(encoding='utf8') as f:
        write(path, (parse(json.loads(line), 'readings') for line in f))
    with path.open(encoding='utf8') as f, SEG.open(encoding='utf8') as orig:
        result = validate(f, orig)
    links.check(result['entries'] == 3720 and not result['counts']['partial'], 'Incomplete parse')
    forward = links.missing.load(path, FORWARD)
    reverse = links.missing.load(PT, links.missing.REVERSE)
    pt, back, report = links.build(forward, reverse)
    remaining = annotate(forward, pt, back)
    write(stage/'cross_references.jsonl', [correction({r['id']:r['lexical'] for r in forward})])
    write(stage/'portuguese.jsonl', pt)
    write(stage/'backlinks.jsonl', back)
    with (stage/'unlinked.tsv').open('x', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(remaining[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(remaining)
    links.check(inputs == {p.name:links.digest(p) for p in resources}, 'Inputs changed')
    report.update(inputs=inputs, outputs={p.name:links.digest(p) for p in stage.iterdir()},
                  editorial_links=2, without_either_link=len(remaining), cross_references=1,
                  partial=0, edition='linked-v2')
    (stage/'validation.json').write_text(json.dumps(report, ensure_ascii=False,
                                                    sort_keys=True, indent=2)+'\n', encoding='utf8')


def verify(folder):
    path = folder/'validation.json'
    links.check(links.digest(path) == MANIFEST, 'Unexpected linked-v2 manifest')
    report = json.loads(path.read_bytes())
    for name, digest in report['outputs'].items():
        links.check(links.digest(folder/name) == digest, 'Mismatch in '+name)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', action='store_true', help='Create only if absent')
    parser.add_argument('-o', type=Path, default=OUT)
    args = parser.parse_args()
    out = args.o
    if not out.exists() and not out.is_symlink() and args.build:
        if out == OUT and SHARED.parent.is_dir():
            SHARED.mkdir(exist_ok=True)
        links.check(out.parent.is_dir(), 'Connect the consultation folder first')
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            stage = Path(tmp)/'edition'
            stage.mkdir()
            generate(stage)
            verify(stage)
            links.check(not out.exists() and not out.is_symlink(), 'Destination appeared')
            stage.rename(out)
    report = verify(out)
    print('Verified', out, report['links'], 'direct links,', report['editorial_links'],
          'editorial links,', report['without_either_link'], 'without either link')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)+' — check inputs or Dropbox sync. Existing files preserved.')
