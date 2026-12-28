#!/usr/bin/env python3
"""Extract the Portuguese index and propose exact links in both directions."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import shutil
import tempfile
import unicodedata

if __package__:
    from .segment_entries import layout, SOURCE
else:
    from segment_entries import layout, SOURCE


def key(text):
    return unicodedata.normalize('NFC', ' '.join(text.split()))


def vocabulary(lines):
    current = None
    for line in lines:
        runs = line['runs']
        heads = [i for i,r in enumerate(runs) if round(r['size']) == 13]
        if heads:
            if len(heads)!=1:
                raise ValueError('Unexpected Portuguese fragments')
            pos = heads[0]
            h = runs[pos]
            margin = 72 if line['column']==1 else 320
            if h['x'] < margin+12:
                if current:
                    if not current['equivalents']:
                        raise ValueError('Empty preceding entry '+current['id'])
                    yield current
                current = dict(id='griffiths-2002-pt-%03d-%04d-%d' %
                               (line['page'],h['span'],h['offsets'][0]),
                               portuguese=h['text'], equivalents=[], lines=[])
            elif current and not current['equivalents']:
                current['portuguese'] += ' '+h['text']
            else:
                raise ValueError('Unexpected indented Portuguese line')
            if any(r['text']!='.' for r in runs[:pos]):
                raise ValueError('Unrecognized prefix')
            start = pos+1
        else:
            start = 0
        if not current:
            raise ValueError('Orphan line')
        idx = len(current['lines'])
        current['lines'].append(line)
        # Split type changes inside words (especially the leading hyphen).
        # Semicolons can separate two equivalents on the same physical line.
        text = ''.join(r['text'] for r in runs[start:] if r['text']!='.')
        for part in text.split(';'):
            if part.strip():
                current['equivalents'].append(dict(kbc=part.strip(), line=idx))
    if not current or not current['equivalents']:
        raise ValueError('Incomplete vocabulary')
    yield current


def link(entries, forward):
    index = defaultdict(lambda: defaultdict(list))
    reverse = {}
    for row in forward:
        rid = row['id']
        if rid in reverse or row['source']['pdf_sha256']!=SOURCE:
            raise ValueError('Duplicate ID or wrong forward edition')
        reverse[rid] = []
        lex = row['lexical']
        index[key(lex['headword'])][rid].append(dict(kind='headword', run=0))
        for form in lex['forms']:
            index[key(form['text'])][rid].append(dict(kind=form['kind'],run=form['run']))
    for e in entries:
        for n,eq in enumerate(e['equivalents']):
            matches = index.get(key(eq['kbc']), {})
            heads = [rid for rid, evidence in matches.items()
                     if any(m['kind']=='headword' for m in evidence)]
            if len(heads)>1:
                status = 'multiple_heads'
            elif heads:
                status = 'head_plus_forms' if len(matches)>1 else 'head_only'
            elif matches:
                status = 'multiple_forms' if len(matches)>1 else 'form_only'
            else:
                status = 'unmatched'
            eq.update(status=status, headword_ids=heads, candidates=[])
            for rid, evidence in matches.items():
                eq['candidates'].append(dict(id=rid, evidence=evidence))
                reverse[rid].append(dict(id=e['id'], equivalent=n, status=status))
    return reverse


def extract(path):
    furniture, lines = [], []
    with gzip.open(path,'rt',encoding='utf8') as stream:
        for n,raw in enumerate(stream,1):
            if n<178:
                continue
            if n>239:
                break
            page = json.loads(raw)
            if page['page']!=n or page['source']['sha256']!=SOURCE:
                raise ValueError('Wrong PDF edition or page order')
            lines.extend(layout(page,furniture))
    if [f['page'] for f in furniture if f['kind']=='folio']!=list(range(178,240)):
        raise ValueError('Missing or duplicate folios')
    entries = list(vocabulary(lines))
    if len(set(e['id'] for e in entries)) != len(entries):
        raise ValueError('Duplicate reverse ID')
    return entries, furniture


def write(out, entries, furniture, reverse):
    def stream(name,rows):
        with (out/name).open('x',encoding='utf8') as f:
            for row in rows:
                print(json.dumps(row,ensure_ascii=False,separators=(',',':')),file=f)
    stream('portuguese.jsonl',entries)
    stream('backlinks.jsonl',(dict(id=k,links=v) for k,v in reverse.items()))
    stream('layout.jsonl',furniture)
    counts = Counter()
    with (out/'review.tsv').open('x',encoding='utf8',newline='') as f:
        w = csv.writer(f,delimiter='\t')
        w.writerow(['pdf_page','id','portuguese','kbc','status','candidate_ids'])
        for e in entries:
            for eq in e['equivalents']:
                status = eq['status']
                counts[status]+=1
                if not eq['headword_ids'] or len(eq['headword_ids'])>1:
                    w.writerow([e['lines'][eq['line']]['page'],e['id'],e['portuguese'],
                                eq['kbc'],status,' '.join(c['id'] for c in eq['candidates'])])
    report = dict(pdf_sha256=SOURCE, entries=len(entries),
                  distinct_pt=len({key(e['portuguese']) for e in entries}),
                  equivalents=sum(counts.values()), matches=counts,
                  forward_entries=len(reverse), forward_with_candidates=sum(map(bool,reverse.values())),
                  layout=Counter(x['kind'] for x in furniture))
    (out/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps(report))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reviewed',type=Path)
    parser.add_argument('readings',type=Path)
    parser.add_argument('-o','--out',type=Path,required=True)
    a = parser.parse_args()
    if a.out.exists():
        parser.error('Choose a new directory')
    entries,furniture = extract(a.reviewed)
    with a.readings.open(encoding='utf8') as f:
        reverse = link(entries,map(json.loads,f))
    if len(reverse)!=3720:
        parser.error('Expected the complete forward dictionary')
    a.out.parent.mkdir(parents=True,exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=a.out.parent))
    try:
        write(tmp,entries,furniture,reverse)
        tmp.rename(a.out)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)


if __name__=='__main__':
    main()
