"""Document Griffiths's conventions without inferring a grammatical number category."""
import re

LATER = re.compile(r'^\((?:forma antiga do plural|variação do plural|plural alternativo|alternativo do plural)')
STATUS = {'(não tem forma plural)': 'explicitly_absent', '(só forma plural)': 'plural_only',
          '(forma plural)': 'plural_form', '(formas plurais)': 'plural_form'}

def merged_header(runs):
    """PDF 27: both words share one span. Other multiword heads stay intact."""
    first = runs[0]
    if (first.get('page') == 27 and first.get('span') == 123
            and first['role'] == 'head' and first['text'] == 'apakanigo apakaxedi'
            and len(runs) > 1 and runs[1]['role'] == 'label'
            and runs[1]['text'].split() == ['subst', 'masc']):
        return tuple(first['text'].split())
    return None


def morphology(runs):
    words = [r['text'].strip() for r in runs]
    labels = [i for i, r in enumerate(runs) if r['role'] == 'label']
    noun = next((i for i in labels if re.search(r'\bsubst\b', words[i])), None)
    # Also preserve marked groups in non-nominal headers. Never infer a noun from (ger).
    stop = noun if noun is not None else next(iter(labels), 0)
    flags = []
    groups = []
    later = []
    head = words[0]
    if noun is None and '(ger' not in ' '.join(words[:stop+1]):
        return None
    if noun is not None and ',' in words[stop]:
        flags.append('mixed_label')
    merged = merged_header(runs)
    if merged:
        head, form = merged
        groups.append(dict(forms=[form], run=0, marker=None, marker_runs=[]))
        flags.append('merged_head')
    elif ' ' in head:
        flags.append('multiword_head')

    for j in range(1, stop+1):
        word = words[j]
        if word.startswith('(ger') or word.startswith('(plural alternativo)'):
            marker = '(ger)' if word.startswith('(ger') else '(plural alternativo)'
            ids = [j]
            if word == '(ger' and j < stop and words[j+1].startswith(')'):
                ids.append(j+1)
            if groups and marker in ''.join(words[i] for i in ids):
                groups[-1].update(marker=marker, marker_runs=ids)
            else:
                flags.append('marker_scope')
            continue
        if j == stop or word == ')' or runs[j]['role'] == 'label':
            continue
        for token in re.findall(r'[^,\s]+', word):
            if '/' in token:
                flags.append('slash_scope')
            if '(' in token:
                flags.append('parenthetical_form')
            groups.append(dict(forms=token.split('/'), run=j, marker=None, marker_runs=[]))

    status = 'documented' if groups else 'not_listed'
    evidence = []
    for j in range(stop, len(words)):
        word = words[j]
        for note, value in STATUS.items():
            if note in word:
                status = value
                evidence.append(j)
        if j > stop and LATER.match(word):
            ids = [j]
            while ')' not in words[ids[-1]] and ids[-1]+1 < len(words) and runs[ids[-1]+1]['role']=='note':
                ids.append(ids[-1]+1)
            later.append(dict(text=words[j-1], run=j-1, marker=' '.join(words[i] for i in ids),
                              marker_runs=ids))
            flags.append('later_plural')
        elif 'plural' in word and not any(note in word for note in STATUS):
            flags.append('plural_scope')
    if groups and status != 'documented':
        flags.append('plural_head_with_forms')
    if groups and all(g['marker']=='(ger)' for g in groups):
        flags.append('only_general_listed')
    return dict(is_noun=noun is not None, label_run=stop, headword=head, plurals=groups,
                plural_status=status, status_runs=evidence, later_candidates=later,
                review=sorted(set(flags)))


def enrich(lex, runs, identifier, reviewed=()):
    morph = lex['morphology'] = morphology(runs)
    if morph and 'merged_head' in morph['review']:
        lex['headword'] = morph['headword']
        plural, = morph['plurals'][0]['forms']
        lex['forms'].insert(0, dict(text=plural, run=0, kind='plural'))
    forms = {f['run']: f for f in lex['forms']}
    if morph:
        for group in morph['plurals']:
            if group['run'] in forms:
                forms[group['run']]['kind'] = 'plural'
        # Broken italic markers can be mistaken for Kadiwéu forms by Phase 3.
        for group in morph['plurals']:
            for j in group['marker_runs']:
                if j in forms:
                    lex['forms'].remove(forms.pop(j))
                    lex['notes'].append(dict(kind='note', text=runs[j]['text'], runs=[j]))
        lex['notes'].sort(key=lambda n: n['runs'][0])
    for pair in lex['examples']:
        j = pair['runs'][0]
        if j not in forms:
            raise ValueError('Translation without a form in '+identifier)
        form = forms[j]
        form.update(gloss_pt=pair['pt'], gloss_runs=pair['runs'][1:])
        if j not in reviewed and morph and morph['is_noun'] and re.search(
                r'\b(?:meu|minha|meus|minhas|sua|seu|suas|seus|dele|dela|deles|delas|nosso|nossa|nossos|nossas)\b',
                pair['pt'], re.I):
            form.update(kind='possible_possessed', status='candidate')
            if 'possession' not in morph['review']:
                morph['review'].append('possession')
