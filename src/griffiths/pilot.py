#!/usr/bin/env python3
"""Frozen Phase 5 cohort, local review sheet and stage-specific evaluation."""
import argparse
import base64
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
MANIFEST = HERE.parents[1]/'data/griffiths/resources/pilot_100.json'
PDF = '95c5b4b6c9a4f8fd09a5df6b2caefd88cd4a09856c200c4aa802325eea6aaaf0'
BASE = 'ed5315e54b4273a500a9115e76e2031fd98a9af38450f1fa709eb053a9b41e3c'
LAYERS = ('characters','boundaries','fields')


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cohort():
    rows = json.loads(MANIFEST.read_bytes())
    if len({r['id'] for r in rows}) != 100 or Counter(r['group'] for r in rows) != dict(targeted=50,stratified=50):
        raise ValueError('Invalid cohort')
    return rows


def index(path, prefix=''):
    result = {}
    with path.open(encoding='utf8') as stream:
        for line in stream:
            d = json.loads(line)
            key = prefix+d['id']
            if key in result:
                raise ValueError('Duplicate '+key)
            result[key] = d
    return result


def spans(segment):
    return [[line['page'],r['span'],*r['offsets']] for line in segment['lines'] for r in line['runs']]


def anchors(row):
    return [[r['page'],r['span'],r['start'],r['end']] for r in row['source']['runs']]


def trace(path, pages):
    result = {}
    with gzip.open(path,'rt',encoding='utf8') as stream:
        for line in stream:
            page = json.loads(line)
            if page['page'] in pages:
                if page['source']['sha256'] != PDF:
                    raise ValueError('Different PDF edition')
                for s in page['spans']:
                    result[page['page'],s['order']] = (s['text'],s['text_reviewed'])
    return result


def read_runs(positions, table, column=1):
    result = []
    for p,j,a,b in positions:
        text = table[p,j][column]
        if not 0 <= a < b <= len(text):
            raise ValueError('Invalid span range')
        result.append(text[a:b])
    return result


def fields(row):
    # Compare lexical content, including attachment, without volatile run numbers.
    def project(x):
        if isinstance(x, list):
            return [project(v) for v in x]
        if isinstance(x, dict):
            return {k:project(v) for k,v in x.items()
                    if k not in ('run','runs','marker_runs','gloss_runs','label_run','status_runs','review','status')}
        return x
    lex = project(row['lexical'])
    for sense in lex['senses']:
        sense.pop('marker',None)  # numbering still distinguishes implicit markers
    return lex


def evidence(doc,segment):
    import fitz
    blocks = []
    for line in segment['lines']:
        key = (line['page'],line['column'])
        if not blocks or blocks[-1][0]!=key:
            blocks.append((key,[]))
        blocks[-1][1].append(line['y'])
    images = []
    for (page,col),ys in blocks:
        p = doc[page-1]
        left,right = (61,315) if col==1 else (313,565)
        top,bottom = max(0,min(ys)-41),min(p.rect.height,max(ys)+33)
        pix = p.get_pixmap(matrix=fitz.Matrix(3,3),clip=fitz.Rect(left,top,right,bottom),colorspace=fitz.csGRAY)
        images.append(dict(page=page,column=col,start=100*(min(ys)-13-top)/(bottom-top),
                           end=100*(max(ys)+4-top)/(bottom-top),
                           png=base64.b64encode(pix.tobytes('png')).decode()))
    return images


def build(args):
    import fitz
    if sha(args.pdf)!=PDF or sha(args.records)!=BASE:
        raise ValueError('Build from KDDict.pdf and the reproducible 1.2.0 baseline')
    selected=cohort()
    records=index(args.records)
    segments=index(args.segments,'griffiths-2002-')
    pages={p for item in selected for p in records[item['id']]['source']['pdf_pages']}
    table=trace(args.reviewed,pages)
    items=[]
    with fitz.open(args.pdf) as doc:
        for n,meta in enumerate(selected,1):
            key=meta['id']
            row,seg=records[key],segments[key]
            loc=anchors(row)
            runs=row['source']['runs']
            chars=read_runs(loc,table)
            if spans(seg)!=loc or chars!=[r['text'] for r in runs]:
                raise ValueError('Misaligned inputs at '+key)
            items.append(dict(meta,n=n,head=row['lexical']['headword'],positions=loc,
                              raw=read_runs(loc,table,0), lines=[r['line'] for r in runs],
                              images=evidence(doc,seg), unresolved=row['unresolved'],
                              editorial=row['editorial'],analysis=row['analysis'],
                              proposal=dict(characters=chars,boundaries=loc,fields=fields(row))))
    bundle=dict(baseline=BASE,manifest=sha(MANIFEST),items=items)
    html=(HERE/'pilot.html').read_text(encoding='utf8').replace('@@DATA@@',json.dumps(bundle,ensure_ascii=False).replace('<',r'\u003c'))
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/'review.html').write_text(html,encoding='utf8')
    with (args.out/'pilot.jsonl').open('w',encoding='utf8') as f:
        for item in selected:
            print(json.dumps(records[item['id']],ensure_ascii=False,separators=(',',':')),file=f)
    for item in items:
        del item['images']
    (args.out/'proposals.json').write_text(dump(bundle),encoding='utf8')
    print('100 proposals. Human review pending.')


def score(bundle,reference,table,segments,records):
    """Anchors for restoration stay frozen even when an entry is lost."""
    if any(obj.get('baseline')!=BASE or obj.get('manifest')!=sha(MANIFEST)
           for obj in (bundle,reference)):
        raise ValueError('Different review cohort')
    if [x['id'] for x in bundle['items']] != [x['id'] for x in cohort()]:
        raise ValueError('Changed sample order or membership')
    decisions=reference['decisions']
    if set(decisions)-{x['id'] for x in cohort()}:
        raise ValueError('Foreign decision')
    if not isinstance(decisions,dict):
        raise ValueError('Invalid decision map')
    totals=defaultdict(Counter)
    details=[]
    for item in bundle['items']:
        key=item['id']
        row=records.get(key)
        seg=segments.get(key)
        loc=spans(seg) if seg else None
        found=read_runs(item['positions'],table)
        actual=dict(characters=found,boundaries=loc,fields=fields(row) if row else None)
        result={}
        differences=[]
        reviews=decisions.get(key,{})
        if set(reviews)-set(LAYERS):
            raise ValueError('Unknown layer')
        for layer in LAYERS:
            review=reviews.get(layer)
            outcome='pending'
            if review:
                if not review.get('reviewer','').strip() or not review.get('date'):
                    raise ValueError('Missing review metadata')
                outcome=review['status']
                if outcome not in ('accepted','corrected','deferred'):
                    raise ValueError('Unknown decision')
                if outcome!='accepted' and not review.get('note','').strip():
                    raise ValueError('Justification required')
                if outcome!='deferred':
                    gold=review['expected']
                    if (gold==item['proposal'][layer]) != (outcome=='accepted'):
                        raise ValueError('Inconsistent review at '+key)
                    if layer=='characters' and (not isinstance(gold,list) or len(gold)!=len(found)
                                                or not all(isinstance(x,str) for x in gold)):
                        raise ValueError('Expected one string per source run')
                    if layer=='boundaries' and (not isinstance(gold,list) or not gold or
                            not all(isinstance(x,list) and len(x)==4 and all(type(v)==int for v in x)
                                    and x[0]>0 and x[1]>=0 and 0<=x[2]<x[3] for x in gold)):
                        raise ValueError('Invalid boundary reference')
                    if layer=='fields' and (not isinstance(gold,dict) or set(gold)!=set(item['proposal'][layer])):
                        raise ValueError('Invalid field reference')
                    outcome='match' if actual[layer]==gold else 'mismatch'
                    if layer=='fields' and (result['characters']!='match' or result['boundaries']!='match'
                            or not row or anchors(row)!=loc or [r['text'] for r in row['source']['runs']]!=found):
                        outcome='blocked'
                    if layer=='fields' and outcome=='mismatch':
                        differences=sorted(k for k in set(actual[layer])|set(gold)
                                           if k not in gold or k not in actual[layer] or actual[layer][k]!=gold[k])
            result[layer]=outcome
            for group in ('all',item['group']):
                totals[group][layer+'.'+outcome]+=1
        details.append(dict(id=key,results=result,different_fields=differences))
    summaries={}
    for group,counts in totals.items():
        summaries[group]={}
        for layer in LAYERS:
            ok=counts[layer+'.match']
            scored=ok+counts[layer+'.mismatch']
            summaries[group][layer]=dict(matches=ok,scored=scored,accuracy=ok/scored if scored else None)
    return dict(counts=totals,metrics=summaries,details=details)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='mode',required=True)
    for mode in ['build','score']:
        q=sub.add_parser(mode)
        for name in ['reviewed','segments','records','out']+(['pdf'] if mode=='build' else ['proposals','reference']):
            q.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args()
    if args.mode=='build':
        build(args)
    else:
        bundle=json.loads(args.proposals.read_bytes())
        reference=json.loads(args.reference.read_bytes())
        pages={a[0] for x in bundle['items'] for a in x['positions']}
        report=score(bundle,reference,trace(args.reviewed,pages),
                     index(args.segments,'griffiths-2002-'),index(args.records))
        with args.out.open('x',encoding='utf8') as f:
            f.write(dump(report))
        print(dump(report['counts']))


if __name__=='__main__':
    main()
