"""Python 3.8+. Run in an empty output directory with lexicon.jsonl as argument."""
import csv, json, re, sys
from collections import Counter
from pathlib import Path
counts = Counter()
with open(sys.argv[1],encoding='utf8') as src, open('nouns.tsv','w',encoding='utf8',newline='') as out, open('markers.tsv','w',encoding='utf8',newline='') as mo:
    w=csv.writer(out,delimiter='\t')
    m=csv.writer(mo,delimiter='\t')
    w.writerow('id pdf printed head header_count header_forms ger_form later_candidates combined_count note flags source_text'.split())
    m.writerow('id pdf noun form header'.split())
    for line in src:
        d=json.loads(line)
        r=d['source']['runs']
        t=[x['text'].strip() for x in r]
        page=r[0]['page']
        text=' '.join(t)
        p=next((i for i,x in enumerate(t) if re.search(r'\bsubst\b',x)),None)
        if re.search(r'\(ger\s*\)',text):
            left=text.split('(ger')[0].split()
            m.writerow([d['id'],page,int(p is not None),left[-1], ' '.join(t[:(p or 4)+1])])
        if p is None:
            continue
        flags=[]
        head=t[0]
        prefix=' '.join(t[1:p])
        if head=='apakanigo apakaxedi':
            head,prefix=head.split()
            flags.append('merged_head_review')
        if ' ' in head: flags.append('multiword')
        if 'núm' in t[p]: flags.append('mixed_label')
        general='(ger' in ' '.join(t[:p+1])
        forms=re.split(r'[,\s]+',re.split(r'\((?:ger|plural alternativo)',prefix)[0].strip()) if prefix else []
        if any('(' in x for x in forms): flags.append('parentheses')
        if "/" in prefix: flags.append("slash_review")
        later=[t[i-1] for i in range(p+1,len(t)) if re.match(r'\((?:forma antiga do plural|variação do plural|plural alternativo|alternativo do plural)',t[i])]
        note=next((x for x in ['(não tem forma plural)','(só forma plural)','(forma plural)','(formas plurais)'] if x in text),'')
        if later: flags.append('later_review')
        if 'plura' in text: flags.append('plural_note')
        n=len(forms)
        counts[n,n+len(later),general]+=1
        w.writerow([d['id'],page,page-5,head,n,' | '.join(forms),forms[-1] if general else '', ' | '.join(later),n+len(later),note,' '.join(flags),text])
print('header, combined, ger:',counts)
