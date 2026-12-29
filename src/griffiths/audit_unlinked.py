"""Audit Phase 7 v1 without adding inferred equivalents to the transcription."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import unicodedata

RESOURCE = Path(__file__).resolve().parents[2]/'data/griffiths/resources/phase7_unlinked.tsv'
HASHES = ('cdd9d7ce2f186f37ffccf32fd680c69e521c6c136ad93592bda8faac285c8a42',
          '02c490b04d4858d43366012f61a077278aa2cfaf33fac69eb1d57e1587a01be5',
          '5957046a476d8cfde908c5fd2af74adfdbec717148f1f76dca18348371c271da')


def key(value):
    return unicodedata.normalize('NFC', ' '.join(value.split()))


def read(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('Wrong snapshot: ' + str(path))
    return list(map(json.loads, data.splitlines()))


def joined(strings):
    return ' | '.join(dict.fromkeys(strings))


def audit(forward, pt, back, decisions):
    entries = {f['id']: f for f in forward}
    if len(entries) != len(forward) or list(entries) != [b['id'] for b in back]:
        raise ValueError('Inconsistent inventory')
    empty = [b['id'] for b in back if not b['links']]
    if Counter(empty) != Counter(d['id'] for d in decisions):
        raise ValueError('Check missing or duplicate decisions')
    original, forms, portuguese = (defaultdict(list) for _ in range(3))
    raw = set()
    for r in pt:
        for q in r['equivalents']:
            raw.add(key(q['kbc']))
            evidence = '{} → {} [{}]'.format(r['portuguese'], q['kbc'], r['id'])
            for c in q['candidates']:
                original[c['id']].append(evidence)
            portuguese[key(r['portuguese']).casefold()].append(evidence)
    for b in back:
        if b['links']:
            lex = entries[b['id']]['lexical']
            for a in lex['forms']:
                forms[key(a['text'])].append('{} [{}]'.format(lex['headword'], b['id']))
    for d in decisions:
        f = entries[d['id']]
        lex = f['lexical']
        head = key(lex['headword'])
        matches = [m for s in lex['senses'] if s['gloss_pt']
                   for m in portuguese[key(s['gloss_pt']).casefold()]]
        yield dict(id=f['id'], pdf=','.join(map(str, f['source']['pdf_pages'])),
                   lema=lex['headword'], classe=joined(x['text'] for x in lex['labels']),
                   acepcoes=joined(s['gloss_pt'] or '' for s in lex['senses']),
                   grupo=d['grupo'], acao=d['acao'], nota=d['nota'],
                   equivalente_literal='sim' if head in raw else 'não',
                   candidato_original=joined(original[f['id']]),
                   citado_em_formas_de_verbetes_ligados=joined(forms[head]),
                   glosa_inteira_no_indice=joined(matches),
                   verbete=' '.join(x['text'] for x in f['source']['runs']))


def enrich(rows, forward, pt, rules):
    entries = {f['id']: f['lexical'] for f in forward}
    index = {r['id']: r for r in pt}
    destinations = {r['id']: r for r in rows if r['acao'] == 'decisão editorial'}
    for row in rows:
        row.update(id_pt='', indice='', id_origem='', ref_origem='', forma_impressa='',
                   relacao='', id_destino='', plural_destino='')
    for rule in rules:
        dest = rule['id_destino']
        row = destinations.pop(dest)
        source = entries[rule['id_origem']]
        ref = rule['ref_origem']
        i = int(rule['indice'])
        if i < 0:
            raise ValueError('Negative alignment index')
        a = index[rule['id_pt']]['alignments'][i]
        if ref == 'lema':
            text = source['headword']
            if rule['relacao'] != 'possível variante de':
                raise ValueError('Invalid headword relation')
        else:
            form, = [x for x in source['forms'] if 'r' + str(x['run']) == ref]
            text = form['text']
            if rule['relacao'] != 'associação provisória':
                raise ValueError('Invalid form relation')
        target = dict(id=rule['id_origem'], ref=None if ref == 'lema' else ref)
        if text != a['leitura'] or target not in a['alvos']:
            raise ValueError('Editorial source mismatch')
        plural = joined(x['text'] for x in entries[dest]['forms'] if x['kind']=='plural')
        if ref == 'lema' and not plural:
            raise ValueError('Missing evidence for preferred headword')
        row.update(rule, forma_impressa=text, plural_destino=plural)
    if destinations:
        raise ValueError('Missing editorial relation')
    return rows


def generate(forward, edition):
    paths = [forward, edition/'portuguese.jsonl', edition/'backlinks.jsonl']
    with RESOURCE.open(encoding='utf-8') as stream:
        decisions = list(csv.DictReader(stream, delimiter='\t'))
    with RESOURCE.with_name('phase7_editorial_links.tsv').open(encoding='utf-8') as stream:
        rules = list(csv.DictReader(stream, delimiter='\t'))
    f, pt, back = [read(p, h) for p, h in zip(paths, HASHES)]
    return enrich(list(audit(f, pt, back, decisions)), f, pt, rules)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('forward', type=Path)
    parser.add_argument('edition', type=Path)
    parser.add_argument('-o', type=Path, required=True)
    args = parser.parse_args()
    rows = generate(args.forward, args.edition)
    with args.o.open('x', encoding='utf-8', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(dict(total=len(rows), grupos=Counter(x['grupo'] for x in rows),
                          acoes=Counter(x['acao'] for x in rows),
                          candidatos=sum(bool(x['candidato_original']) for x in rows),
                          literais=sum(x['equivalente_literal']=='sim' for x in rows)),
                     ensure_ascii=False))


if __name__ == '__main__':
    main()
