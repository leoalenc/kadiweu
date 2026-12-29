"""Build a private, reversible Phase 7 edition. Python 3.8+."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import tempfile

if __package__:
    from . import review_candidates as forms, review_unmatched as missing
else:
    import review_candidates as forms
    import review_unmatched as missing

PAIR = 'quebra de linha'
SPLIT = 'possível junção de lemas'
AUTO = 'automático'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def reviews(forward, reverse):
    decisions = {}
    for path, module in [(missing.TABLE, missing), (forms.DECISIONS, forms)]:
        with path.open(encoding='utf-8') as stream:
            rows = list(csv.DictReader(stream, delimiter='\t'))
        # Reuse coverage, run, sense, fragment and candidate checks from each audit.
        list(module.review(forward, reverse, rows))
        for row in rows:
            key = row['id_pt'], int(row['indice'])
            check(key not in decisions, 'Duplicate review: %s' % (key,))
            check(row['estado'] in ('proposta', 'adjudicado'), 'Review still open')
            ids = row.get('alvos', row.get('comparar')).split(',')
            refs = row['referencias'].split(',') if 'referencias' in row else [None]*len(ids)
            check(len(ids) == len(refs) and len(set(ids)) == len(ids), 'Invalid targets')
            check(len(ids) == 1 or row['classe'] == SPLIT or 'alvos' in row,
                  'Comparison IDs need an explicit decision')
            decisions[key] = dict(estado=row['estado'], classe=row['classe'],
                                  nota=row['nota'], tabela=path.name,
                                  alvos=[dict(id=k, ref=r) for k, r in zip(ids, refs)])
    return decisions


def align(entry, heads, pending):
    eq = entry['equivalents']
    groups = []
    i = 0
    while i < len(eq):
        q = eq[i]
        d = pending.pop((entry['id'], i), None)
        indices = [i]
        evidence = []
        if d is None:
            check(q['status'] in ('head_only', 'head_plus_forms')
                  and len(q['headword_ids']) == 1, 'Missing review')
            targets = [dict(id=q['headword_ids'][0], ref=None)]
            status = AUTO
        else:
            targets, status = d['alvos'], d['estado']
            evidence.append(dict(indice=i, **d))
            if d['classe'] == PAIR:
                check(i+1 < len(eq) and len(targets) == 1, 'Incomplete pair')
                indices.append(i+1)
                second = pending.pop((entry['id'], i+1), None)
                if second:
                    check(second['classe'] == 'expressão' and second['estado'] == status
                          and [x['id'] for x in second['alvos']] == [targets[0]['id']],
                          'Inconsistent continuation')
                    targets = second['alvos']
                    evidence.append(dict(indice=i+1, **second))
                else:
                    check(len(eq[i+1]['headword_ids']) == 1, 'Unreviewed continuation')
            check(d['classe'] != 'expressão', 'Orphan continuation')
        reading = ' '.join(eq[n]['kbc'] for n in indices)
        if len(indices) == 2:
            check(reading == ' '.join(heads[targets[0]['id']].split()), 'Wrong phrase')
        parts = [(reading, targets)]
        if d and d['classe'] == SPLIT:
            parts = [(heads[t['id']], [t]) for t in targets]
            check(len(parts) == 2 and ''.join(t for t, _ in parts) == reading, 'Bad split')
        for text, links in parts:
            groups.append(dict(indices=indices, leitura=text, estado=status,
                               revisoes=evidence, alvos=links))
        i = indices[-1]+1
    return groups


def validate(original, linked, backward, heads):
    check(len(original) == len(linked), 'Entry count changed')
    check([b['id'] for b in backward] == list(heads), 'Forward inventory changed')
    direct, inverse = Counter(), Counter()
    for old, new in zip(original, linked):
        check(old == {k:v for k,v in new.items() if k != 'alignments'}, 'Source changed')
        consumed = []
        for j, g in enumerate(new['alignments']):
            indices = g['indices']
            if g['revisoes'] and g['revisoes'][0]['classe'] == SPLIT:
                if indices == consumed[-1:]:
                    check(new['alignments'][j-1]['leitura'] + g['leitura']
                          == old['equivalents'][indices[0]]['kbc'], 'Split changed')
                else:
                    consumed.extend(indices)
            else:
                consumed.extend(indices)
            check(g['alvos'] and len({a['id'] for a in g['alvos']}) == len(g['alvos']),
                  'Empty or duplicate link')
            for a in g['alvos']:
                check(a['id'] in heads, 'Unknown target')
                direct[old['id'], j, tuple(indices), g['estado'], a['id'], a['ref']] += 1
        check(consumed == list(range(len(old['equivalents']))), 'Incomplete coverage')
    for b in backward:
        for l in b['links']:
            inverse[l['id'], l['alignment'], tuple(l['indices']), l['estado'],
                    b['id'], l['ref']] += 1
    check(direct == inverse and all(n == 1 for n in direct.values()), 'Backlink mismatch')
    return len(direct)


def build(forward, reverse):
    heads = {f['id']:f['lexical']['headword'] for f in forward}
    check(len(heads) == len(forward) and len({r['id'] for r in reverse}) == len(reverse),
          'Duplicate entry ID')
    pending = reviews(forward, reverse)
    counts = Counter(d['estado'] for d in pending.values())
    linked, back = [], {k:[] for k in heads}
    for e in reverse:
        groups = align(e, heads, pending)
        linked.append(dict(e, alignments=groups))
        for j, g in enumerate(groups):
            for a in g['alvos']:
                back[a['id']].append(dict(id=e['id'], alignment=j, indices=g['indices'],
                                          estado=g['estado'], ref=a['ref']))
    check(not pending, 'Unused reviews')
    backward = [dict(id=k, links=v) for k,v in back.items()]
    edges = validate(reverse, linked, backward, heads)
    stats = Counter(g['estado'] for e in linked for g in e['alignments'])
    report = dict(portuguese=len(reverse), forward=len(heads),
                  raw_equivalents=sum(len(e['equivalents']) for e in reverse),
                  review_rows=counts, readings=sum(stats.values()), by_status=stats,
                  links=edges, forward_without_links=sum(not v for v in back.values()))
    return linked, backward, report


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('forward', type=Path)
    parser.add_argument('reverse', type=Path)
    parser.add_argument('-o', type=Path, required=True)
    args = parser.parse_args()
    out = args.o
    check(not out.exists() and not out.is_symlink(), 'Choose a new output directory')
    # The corrected shared span changes the forward file only.
    forward_sha = digest(args.forward)
    check(forward_sha in (missing.FORWARD,
                          'fd11ed1c6323fca32a3c6cfe1022fd272c471fe1930975224574ecb9a35d42c4'),
          'Unexpected forward snapshot')
    forward = missing.load(args.forward, forward_sha)
    reverse = missing.load(args.reverse, missing.REVERSE)
    inputs = {p.name:digest(p) for p in (missing.TABLE, forms.DECISIONS)}
    linked, backward, report = build(forward, reverse)
    check(inputs == {p.name:digest(p) for p in (missing.TABLE, forms.DECISIONS)},
          'Review tables changed during build')
    report['inputs'] = dict(inputs, readings=forward_sha, portuguese=missing.REVERSE)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp)/'edition'
        stage.mkdir()
        report['outputs'] = {}
        for name, rows in [('portuguese.jsonl', linked), ('backlinks.jsonl', backward)]:
            path = stage/name
            with path.open('w', encoding='utf-8') as stream:
                for row in rows:
                    print(json.dumps(row, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')), file=stream)
            report['outputs'][name] = digest(path)
        (stage/'validation.json').write_text(json.dumps(report, ensure_ascii=False,
                                                       sort_keys=True, indent=2)+'\n',
                                             encoding='utf-8')
        check(not out.exists() and not out.is_symlink(), 'Destination changed')
        stage.rename(out)
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))


if __name__ == '__main__':
    main()
