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
    'griffiths-2002-kbc-040-0124': ('-dinati(ta)', '9eff9ac5dff204bc93d343c6a57530269f4b1fd01f3e0bf3d1b79415bccc7417'),
    'griffiths-2002-kbc-093-0104': ('japayo', 'a850869dffe6c028f6ac3d4258a80f76a3f94960c57c7a5a3477f9d38b72e33e'),
    'griffiths-2002-kbc-104-0082': ('lélaǥa', 'b4ac21bcdcc17f5e5847d24c0d44a14369f4b903df32143ce1a45e4b941f0a01'),
    'griffiths-2002-kbc-112-0018': ('liniogo', '17f91c9306f4ac3a5634b7cfa67a9932f3082ab120e3d5cf07f460d3b35ee23f'),
    'griffiths-2002-kbc-121-0195': ('malekidata', 'b39c3c54238689d3b9fd6c9704c611e0a6b075af8c45d1e741ed92804d722505'),
    'griffiths-2002-kbc-026-0140': ('anodiotibece', 'a72207ec0fb393aa8456de27536c3ed39aeb08f645a6a2040c42f2fa7ca11e10'),
    'griffiths-2002-kbc-040-0155': ('-dinaxilake(tibece)', '4a99c5173f448ac59d8d4e31078f30da4e3400beacf24445a38dac3222c3e5cc'),
    'griffiths-2002-kbc-055-0165': ('etogo-wayo', 'd076b931c150f98856f741cc3bd0481d044b2e2baf9d074f2d946a9374a10c40'),
    'griffiths-2002-kbc-069-0070': ('ǥonowienoǥodi', '599731af201b91fb11f1c7d1cfa353a36ad857f5550bb5a5b7d8fe1e2ddb4312'),
    'griffiths-2002-kbc-082-0013': ('-ilecati(tece)', '01358e97ec3f6141ccc441653e07b819ee8ccfa96ca5d851eef0cab87ced99c4'),
    'griffiths-2002-kbc-099-0056': ('lamenaǥaneǥegi(tema)', '11e61043b447cf9e6606d0cf6410f3cc3018ee67be8e5696328b96e5785e4ea3'),
    'griffiths-2002-kbc-106-0079': ('libeyaceǥegi', '64eb9ace2a5b11c5208d1e42257e47d5dc864d2f037f0a114ee52f8d44a555c0'),
    'griffiths-2002-kbc-111-0229': ('linagi', '9ea90d33ab9bbd72997cb5cbe15fbfb8f018ec273ad4605530929cf8ee63763d'),
    'griffiths-2002-kbc-117-0119': ('loiigi', 'e8663fca1e44add7bcbe887265f6042c1e0245c579f5374fcbede9e9761929bc'),
    'griffiths-2002-kbc-135-0283': ('nibatadi', '449e9643c495bee551cb31ddb43eaba9d6d86fda6bec27468ed2ab6ff7a31a02'),
    'griffiths-2002-kbc-148-0023': ('nitiiǥa', '83aae2b184e28c84d2a058fd88e6e870ff9c9afc37c3f40e562c364b3cadcabd'),
    'griffiths-2002-kbc-149-0025': ('niweewe', '1badc07ded5dbcc7bc5dc9e1a27a81833f8ec343d6662afffb17b8d86a86ea8e'),
    'griffiths-2002-kbc-155-0235': ('notanigi', 'f4e6ffe005bb9c8219cc7ff077fd3c8248187c50000093d7e516ddf159850a46'),
    'griffiths-2002-kbc-152-0177': ('-noǥoja', 'ce7c864378b6daa12e58cf60733b2901001c04dad8b83ed785f6a1c8ca9263eb'),
    'griffiths-2002-kbc-035-0084': ('-bodigi', '1abe33cfaad9306ea009840986088aa3af32d8c1c7385adf0736a4d2fe41347b'),
    'griffiths-2002-kbc-068-0131': ('ǥonitiǥa', '292ad74cd91b6a8426c81a6c9ea7a82f7180d9631cb6a6bd1aaf0a07438109e2'),
    'griffiths-2002-kbc-085-0232': ('iniotagodi(te)', '82c95490e5a65dbb8ba5adc85f37c907c5b9508c65ce9c53308c4cd6bb95a869'),
    'griffiths-2002-kbc-095-0180': ('joaniǥiniaa', '8ab95e8af1c96378aa10610a7074e8c5f6ed7b81b807a6f8b49bb46741c1d41b'),
    'griffiths-2002-kbc-111-0186': ('limeedi', '543ad86c4673af91cff6135f64671bf5c74bfa661f1e90ef8d9f023a717c9288'),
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
    def resolve(reason, ids):
        # Fail on drift in the upstream parser, even with unchanged source.
        row['unresolved'].remove(dict(reason=reason, runs=ids))

    # Source-specific decisions from the 33-entry layout audit.
    if h=='-dinati(ta)':
        last.update(explanations_pt=[words[7]], runs=[5,6,7])
        senses.append(dict(number=None, numbering='unnumbered', marker=None,
                           gloss_pt=words[8], explanations_pt=[], runs=[8]))
    elif h in ('japayo', 'lélaǥa', 'malekidata'):
        # Only reviewed equivalents are separated. Never split on commas.
        groups = {'japayo': [[3],[4]], 'lélaǥa': [[5],[6]],
                  'malekidata': [[2],[3,4]]}[h]
        last['equivalents_pt'] = [
            dict(text=' '.join(words[i] for i in ids), runs=ids) for ids in groups]
        last['explanations_pt'] = []
    elif h=='liniogo':
        # Run 10 contains the end of the explanation and start of the note.
        end, note = words[10].split(', ', 1)
        last.update(explanations_pt=[words[9]+' '+end], runs=[7,8,9,10])
        lex['notes'].append(dict(kind='plural_note', text=note+' '+words[11],
                                 runs=[10,11]))
    elif h in ('-dinaxilake(tibece)', 'nibatadi', 'nitiiǥa', 'niweewe', 'notanigi'):
        first.update(gloss_pt=' '.join(words[i] for i in first['runs']),
                     explanations_pt=[])
    elif h=='lamenaǥaneǥegi(tema)':
        first.update(gloss_pt=words[3]+' '+words[4], explanations_pt=[words[5]])
    elif h=='anodiotibece':
        # One printed annotation interrupted at a lexical hyphen.
        forms[:] = [f for f in forms if f['run'] not in (6,7)]
        lex['relations'] = [r for r in lex['relations'] if r['runs']!=[7]]
        form, = [f for f in forms if f['run']==5]
        form['annotation_pt'] = dict(text=words[6]+words[7], runs=[6,7])
    elif h in ('etogo-wayo', 'libeyaceǥegi', '-ilecati(tece)'):
        j = {'etogo-wayo':4, 'libeyaceǥegi':8, '-ilecati(tece)':6}[h]
        k = j+1
        forms[:] = [f for f in forms if f['run']!=k]
        form, = [f for f in forms if f['run']==j]
        form.update(gloss_pt=words[k], gloss_runs=[k])
        lex['examples'].append(dict(kbc=words[j], pt=words[k],
                                    runs=[j,k], status='candidate'))
        lex['examples'].sort(key=lambda pair: pair['runs'][0])
        if h=='-ilecati(tece)':
            detach(last,[k])
        if h=='libeyaceǥegi':
            # The following text identifies the second plural explicitly.
            detach(last,[10])
            lex['notes'].append(dict(kind='note', text=words[10], runs=[10]))
    elif h=='loiigi':
        lex['notes'] = [dict(kind='note', text=' '.join(words[9:12]), runs=[9,10,11])]
    elif h=='linagi':
        # Comma follows the Portuguese index on PDF 222.
        first.update(gloss_pt=words[3]+', '+words[4], explanations_pt=[words[5]])
    elif h=='ǥonowienoǥodi':
        # The index on PDF 197 groups both equivalents under one heading.
        last.update(gloss_pt=words[6]+', '+words[7], explanations_pt=[words[10]])
    elif h=='-noǥoja':
        # The reciprocal entry on PDF 159 confirms both the hyphen and gloss.
        name = words[4]+words[5]
        forms[:] = [dict(text=name, run=4, kind='related', gloss_pt=words[6],
                         gloss_runs=[6], status='candidate')]
        lex['relations'].append(dict(kind='related_form', source_text=name,
            runs=[4,5], target_id='griffiths-2002-kbc-159-0208', status='candidate'))
        lex['examples'].append(dict(kbc=name, pt=words[6], runs=[4,6], status='candidate'))
        resolve('unassigned_run', [4])
    elif h in ('-bodigi', 'limeedi', 'nimeedi', '-nigiwogo'):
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
            # PDF 95 and 204 distinguish joaniǥinaa. No independent gloss
            # is printed for joaniǥiniaa. Preserve the null and the evidence.
            first['explanations_pt'] = []
            resolve('no_distinct_gloss', [2])
        else:
            detach(first, [i])
            forms[0]['kind']='plural'
            f = forms[1]
            target, = [key for key,(name,_) in READINGS.items() if name==f['text']]
            f['target_id']=target
            lex['relations'].insert(0,dict(kind=f['kind'],source_text=f['text'],
                target_id=target,runs=[f['run']],status='candidate'))
    elif h=='iniotagodi(te)':
        gloss, note = words[10].split('  ',1)
        forms[-1].update(gloss_pt=gloss,gloss_runs=[10],
                         usage_notes_pt=[dict(text=note+' '+words[11],runs=[10,11])])
        lex['examples'][-1].update(pt=gloss,runs=[9,10])
    elif h=='-oxilece(ta)':
        first.update(gloss_pt=words[2],explanations_pt=[words[3]+words[4]])
    elif h=='yagaagena':
        first.update(gloss_pt=' '.join(words[i] for i in first['runs']), explanations_pt=[])
