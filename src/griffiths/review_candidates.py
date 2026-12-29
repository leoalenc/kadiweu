"""Review homographs and secondary matches without rewriting Phase 7."""
import argparse
import csv
from pathlib import Path

if __package__:
    from .review_unmatched import FORWARD, REVERSE, TABLE, load
else:
    from review_unmatched import FORWARD, REVERSE, TABLE, load

DECISIONS = TABLE.with_name('phase7_candidates.tsv')
STATUSES = {'multiple_heads', 'form_only', 'multiple_forms'}


def describe(entry, ref, text, group):
    lex = entry['lexical']
    head = lex['headword']
    if ref.startswith('s') and 1 <= int(ref[1:]) <= len(lex['senses']):
        sense = lex['senses'][int(ref[1:]) - 1]
        gloss = ' / '.join([sense['gloss_pt']] + sense['explanations_pt'])
        if group == 'homógrafos' and head != text:
            raise ValueError('Headword mismatch')
        if group == 'expressão' and ' '.join(head.split()) != text:
            raise ValueError('Broken continuation')
        if group == 'variante' and text not in head.split('/')[0].replace(' ', '').split(','):
            raise ValueError('Variant mismatch')
        if group == 'segmento opcional' and head.split('(')[0] != text:
            raise ValueError('Stem mismatch')
    elif ref.startswith('r'):
        form, = [f for f in lex['forms'] if f['run'] == int(ref[1:]) and f['text'] == text]
        gloss = form.get('gloss_pt') or {'inflectional_form': 'forma flexionada'}.get(form['kind'], form['kind'])
    else:
        raise ValueError('Invalid reference: ' + ref)
    label = ' '.join(x['text'] for x in lex['labels'])
    return '{} {} [{}] {}'.format(head, label, ref, gloss)


def review(forward, reverse, decisions):
    entries = {f['id']: f for f in forward}
    pending = {(r['id'], i): (r, q) for r in reverse
               for i, q in enumerate(r['equivalents']) if q['status'] in STATUSES}
    for d in decisions:
        i = int(d['indice'])
        r, q = pending.pop((d['id_pt'], i))
        ids, refs = d['alvos'].split(','), d['referencias'].split(',')
        if (len(ids) != len(refs) or len(set(ids)) != len(ids)
                or d['estado'] not in ('proposta', 'adjudicado', 'em aberto')
                or (len(ids) > 1 and d['estado'] == 'proposta')):
            raise ValueError('Invalid targets in ' + r['id'])
        start = i
        if d['classe'] == 'expressão':
            if not i or r['equivalents'][i-1]['line'] + 1 != q['line']:
                raise ValueError('Missing previous line')
            start -= 1
        text = ' '.join(x['kbc'] for x in r['equivalents'][start:i+1])
        if q['status'] == 'multiple_heads' and not set(ids) <= set(q['headword_ids']):
            raise ValueError('Unexpected homograph')
        details = [describe(entries[k], ref, text, d['classe']) for k, ref in zip(ids, refs)]
        yield dict(portugues=r['portuguese'], kbc=q['kbc'], leitura=text,
                   pdf_pt=r['lines'][q['line']]['page'], tipo=q['status'],
                   comparacao=' | '.join(details),
                   pdf_kbc=' | '.join(','.join(map(str, entries[k]['source']['pdf_pages']))
                                     for k in ids),
                   candidatos_originais=','.join(c['id'] for c in q['candidates']), **d)
    if pending:
        raise ValueError('Missing reviews: %d' % len(pending))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('forward', type=Path)
    parser.add_argument('reverse', type=Path)
    parser.add_argument('-o', required=True, type=Path)
    args = parser.parse_args()
    with DECISIONS.open(encoding='utf-8') as stream:
        rows = list(review(load(args.forward, FORWARD), load(args.reverse, REVERSE),
                           csv.DictReader(stream, delimiter='\t')))
    with args.o.open('x', encoding='utf-8', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main()
