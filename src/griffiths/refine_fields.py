"""Candidate refinements after the frozen 1.2 projection. Never edit source runs."""
import re

MARKERS = {'(forma fem)': 'feminine', '(forma masc)': 'masculine',
           '(forma dim)': None}


def detach(sense, ids):
    sense['runs'] = [i for i in sense['runs'] if i not in ids]
    sense['explanations_pt'] = []


def refine(row, readings=False):
    mode = 'readings' if readings else 'rules'
    row.update(schema_version='1.3.0', refinement=mode)
    if row['editorial']:
        return row  # Existing human decisions take precedence.
    lex = row['lexical']
    runs = row['source']['runs']
    words = [r['text'] for r in runs]
    senses = lex['senses']
    forms = {f['run']: f for f in lex['forms']}
    consumed = set()
    for j, form in forms.items():
        if runs[j]['role'] != 'related_form' or j+1 >= len(words):
            continue
        if form['kind'] == 'possible_possessed' and form['text'].startswith('-') and (
                form['gloss_pt'].endswith((' (dele)', ' (dela)'))):
            form['kind'] = 'related'
        if words[j+1]==')' and re.search(r'\([^()]+$', words[j]):
            for link in lex['relations']:
                if link['runs']==[j] and link['kind']=='related_form':
                    form['text'] += ')'
                    link.update(source_text=form['text'], runs=[j,j+1])
                    for pair in lex['examples']:
                        if pair['runs'][0]==j:
                            pair['kbc']=form['text']
                    consumed.add(j+1)
                    break
            continue
        ids = [j+1]
        if words[j+1] == '(' and j+2 < len(words):
            ids.append(j+2)
        marker = ''.join(words[i] for i in ids)
        if marker in MARKERS and form.get('gloss_runs')==ids:
            del form['gloss_runs'], form['gloss_pt']
            lex['examples'] = [p for p in lex['examples'] if p['runs'][0]!=j]
        elif runs[ids[-1]]['role'] not in ('note', 'italic_form'):
            continue
        if marker in MARKERS and 'gloss_pt' not in form:
            gender = MARKERS[marker]
            form.update(kind='inflectional_form' if gender else 'diminutive', status='candidate')
            if gender:
                form['gender'] = gender
            lex['relations'] = [r for r in lex['relations']
                                if not (r['kind']=='related_form' and r['runs']==[j])]
        elif marker not in ('(fala do homem)', '(fala da mulher)'):
            continue
        form['annotation_pt'] = dict(text=marker, runs=ids)
        consumed.update(ids)
    lex['forms'] = [f for j,f in forms.items() if j not in consumed]
    lex['notes'] = [n for n in lex['notes'] if not consumed.issuperset(n['runs'])]
    morph = lex['morphology']
    if morph:
        if not any(f['kind']=='possible_possessed' for f in lex['forms']):
            morph['review'] = [v for v in morph['review'] if v!='possession']
        for g in morph['plurals']:
            ids = g['marker_runs']
            if len(ids)>1 and ''.join(words[i] for i in ids)=='(ger)':
                for n in lex['notes']:
                    if n['runs']==ids[:1]:
                        n.update(text='(ger)', runs=ids)
                        consumed.update(ids)
    # An explicit ordinal outranks a substring match for "alternativos".
    for i, word in enumerate(words):
        match = re.match(r'^(\d+)º significado\b', word)
        if not match or runs[i]['role']!='explanation':
            continue
        targets = [s for s in senses if s['number']==int(match[1])]
        if len(targets)!=1 or targets[0]['explanations_pt']:
            continue
        ids = list(range(i,len(words)))
        if not all(runs[k]['role']=='explanation' for k in ids):
            continue
        phrase = ' '.join(words[i:])
        for s in senses:
            if s['explanations_pt']==[phrase]:
                detach(s,ids)
        lex['relations'] = [r for r in lex['relations'] if r['runs']!=ids]
        targets[0]['runs'].extend(ids)
        targets[0]['explanations_pt'] = [phrase]
    if senses:
        last = senses[-1]
        if len(last['explanations_pt'])==1 and 'forma fem significa' in last['explanations_pt'][0]:
            ids = [i for i in last['runs'] if runs[i]['role']=='explanation']
            lex['explanations_pt'].append(dict(text=last['explanations_pt'][0], runs=ids))
            detach(last, ids)
    row['unresolved'] = [p for p in row['unresolved']
                         if p['reason']!='unassigned_run' or not consumed.issuperset(p['runs'])]
    if readings:
        interpret(row, words)
    row['parse_status'] = 'partial' if row['unresolved'] else 'candidate'
    return row


# Candidate readings bound to the exact segmented input, including layout.
READINGS = {
    'griffiths-2002-kbc-024-0089': ('anibadaaneǥegi', '099dffcd4f9c385584054d25adb24675b0add0a03fe2c235d79bf6f04e5bda8c'),
    'griffiths-2002-kbc-035-0084': ('-bodigi', '1abe33cfaad9306ea009840986088aa3af32d8c1c7385adf0736a4d2fe41347b'),
    'griffiths-2002-kbc-043-0154': ('dinoomatewamigi', 'bcc29b6b8b0121ad039f6144f99965b330d7e061939d599ca32e8d78dfc606b0'),
    'griffiths-2002-kbc-068-0131': ('ǥonitiǥa', '292ad74cd91b6a8426c81a6c9ea7a82f7180d9631cb6a6bd1aaf0a07438109e2'),
    'griffiths-2002-kbc-085-0232': ('iniotagodi(te)', '82c95490e5a65dbb8ba5adc85f37c907c5b9508c65ce9c53308c4cd6bb95a869'),
    'griffiths-2002-kbc-095-0180': ('joaniǥiniaa', '8ab95e8af1c96378aa10610a7074e8c5f6ed7b81b807a6f8b49bb46741c1d41b'),
    'griffiths-2002-kbc-101-0013': ('lateka(tece)', 'cc4ed51eda260d8657eb92717cdfe629e1eb5db2b70096dc9c84ff9c4b01d5c5'),
    'griffiths-2002-kbc-111-0186': ('limeedi', '543ad86c4673af91cff6135f64671bf5c74bfa661f1e90ef8d9f023a717c9288'),
    'griffiths-2002-kbc-119-0211': ('lotiidi', 'a9cdd7fd9c2ed916b20676e482683e7d0498456256b96945094aad36e3b48634'),
    'griffiths-2002-kbc-121-0207': ('manataǥa', '23a871b77cb80813bbb3261881381a0d565cc54ea69354f2a7a7c2813007e00e'),
    'griffiths-2002-kbc-126-0053': ('naǥani', '9f3e5ccf0e963e575f08982d12e4a97156982f1f938e771d87c6da7c2bbfdc6a'),
    'griffiths-2002-kbc-140-0019': ('-nigiwogo', '267e3e029b264a06641303bf65fa70bc6c2143aca08bca17785cfbacf471b70e'),
    'griffiths-2002-kbc-141-0182': ('niǥini', '21f3480afd808e218fdd60dec0fc7e1b4946abd1b79c9a27739a6658a332ba3f'),
    'griffiths-2002-kbc-144-0254': ('nimeedi', '7b36033eaef4a79a137ac6da2e673317e45ea75f5c511c9ed784702b55d26d5a'),
    'griffiths-2002-kbc-168-0013': ('-oxilece(ta)', '5e0200751605b878a131b7809411ce64549338d9e7d5664ca0f7013aad105cdf'),
    'griffiths-2002-kbc-172-0123': ('yagaagena', '6995ef4c8c8953f2a5af92bbabb7b89efbb0dfff2452f2b31eb5a37c1638d186'),
}


def interpret(row, words):
    rule = READINGS.get(row['id'])
    if not rule:
        return
    lex = row['lexical']
    h = lex['headword']
    if rule != (h, row['source']['segment_sha256']):
        raise ValueError('Stale candidate reading: '+row['id'])
    senses, forms = lex['senses'], lex['forms']
    first, last = senses[0], senses[-1]
    if h in ('-bodigi', 'limeedi', 'nimeedi', '-nigiwogo'):
        ids = last['runs'][-1:]
        gloss, = last['explanations_pt']
        detach(last, ids)
        usage = []
        if h=='-nigiwogo':
            marker, gloss, note = gloss.split(', ')
            usage.append(note)
            lex['notes'].append(dict(kind='note', text=marker, runs=ids))
        senses.append(dict(number=None, numbering='unnumbered', marker=None,
                           gloss_pt=gloss, explanations_pt=usage, runs=ids))
    elif h=='ǥonitiǥa':
        first['explanations_pt'] = last['explanations_pt']
        first['runs'].append(7)
        detach(last,[7])
    elif h in ('naǥani','niǥini','joaniǥiniaa'):
        i = first['runs'][-1]
        lex['explanations_pt'].append(dict(text=words[i],runs=[i]))
        # Retain evidence for the unglossed placeholder sense.
        if h=='joaniǥiniaa':
            first['explanations_pt'] = []
        else:
            detach(first, [i])
            forms[0]['kind']='plural'
            f = forms[1]
            target, = [key for key,(name,_) in READINGS.items() if name==f['text']]
            f['target_id']=target
            lex['relations'].insert(0,dict(kind=f['kind'],source_text=f['text'],
                target_id=target,runs=[f['run']],status='candidate'))
    elif h=='lotiidi':
        first.update(gloss_pt=words[2],runs=[2])
        forms[0].update(gloss_pt=words[4],gloss_runs=[4])
        lex['examples'].append(dict(kbc=words[3],pt=words[4],runs=[3,4],status='candidate'))
    elif h=='iniotagodi(te)':
        gloss, note = words[10].split('  ',1)
        forms[-1].update(gloss_pt=gloss,gloss_runs=[10],
                         usage_notes_pt=[dict(text=note+' '+words[11],runs=[10,11])])
        lex['examples'][-1].update(pt=gloss,runs=[9,10])
    elif h=='-oxilece(ta)':
        first.update(gloss_pt=words[2],explanations_pt=[words[3]+words[4]])
    else:
        # Gloss boundaries supported by the reverse index (see documentation).
        stop = {'anibadaaneǥegi':4, 'lateka(tece)':3, 'dinoomatewamigi':5,
                'manataǥa':3, 'yagaagena':5}[h]
        tail = ' '.join(words[i] for i in first['runs'] if i>=stop)
        first.update(gloss_pt=' '.join(words[i] for i in first['runs'] if i<stop),
                     explanations_pt=[tail] if tail else [])
        row['unresolved']=[p for p in row['unresolved'] if p['reason']!='no_distinct_gloss']
