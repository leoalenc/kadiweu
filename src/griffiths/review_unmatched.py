"""Render the Phase 7 comparison without changing either dictionary."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

TABLE = Path(__file__).resolve().parents[2] / 'data/griffiths/resources/phase7_unmatched.tsv'
FORWARD = 'cdd9d7ce2f186f37ffccf32fd680c69e521c6c136ad93592bda8faac285c8a42'
REVERSE = '77a35742b1e831134900a155d8bb359b6fa2243bdd94bf9e04f1018b40b4497e'


def load(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Unexpected snapshot: ' + str(path))
    return [json.loads(line) for line in data.splitlines()]


def review(forward, reverse, decisions):
    heads = {f['id']: f for f in forward}
    pending = {(e['id'], i): e for e in reverse
               for i, q in enumerate(e['equivalents']) if not q['candidates']}
    for d in decisions:
        i = int(d['indice'])
        e = pending.pop((d['id_pt'], i))
        q = e['equivalents'][i]
        refs = [heads[key] for key in d['comparar'].split(',')]
        labels = [f['lexical']['headword'] for f in refs]
        following = ''
        if d['classe'] == 'quebra de linha':
            other = e['equivalents'][i + 1]
            following = other['kbc']
            if (other['line'] != q['line'] + 1 or
                    ' '.join(labels[0].split()) != q['kbc'] + ' ' + following):
                raise ValueError(e['id'])
        if d['classe'] == 'possível junção de lemas' and ''.join(labels) != q['kbc']:
            raise ValueError(e['id'])
        yield dict(portugues=e['portuguese'], kbc=q['kbc'], seguinte=following,
                   pdf_pt=e['lines'][q['line']]['page'], estado=d['estado'],
                   classe=d['classe'], lemas=' | '.join(labels),
                   acepcoes=' | '.join(' / '.join(s['gloss_pt'] or ''
                                      for s in f['lexical']['senses']) for f in refs),
                   pdf_kbc=' | '.join(','.join(map(str, f['source']['pdf_pages']))
                                      for f in refs), **{k: ('' if v == '-' else v) for k, v in d.items()
                                                        if k not in ('estado', 'classe')})
    if pending:
        raise ValueError('Missing reviews: %d' % len(pending))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('forward', type=Path)
    parser.add_argument('reverse', type=Path)
    parser.add_argument('-o', required=True, type=Path)
    args = parser.parse_args()
    with TABLE.open(encoding='utf-8') as stream:
        rows = list(review(load(args.forward, FORWARD), load(args.reverse, REVERSE),
                           csv.DictReader(stream, delimiter='\t')))
    with args.o.open('x', encoding='utf-8', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main()
