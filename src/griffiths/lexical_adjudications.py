"""Apply reviewed readings to a lexical projection, never to the PDF trace."""
from copy import deepcopy
import json
from pathlib import Path

RESOURCE = Path(__file__).resolve().parents[2]/'data/griffiths/resources/lexical_adjudications.json'
DATA = json.loads(RESOURCE.read_bytes())
DECISIONS = {d['id']:d for d in DATA['decisions']}
if len(DECISIONS) != len(DATA['decisions']):
    raise ValueError('Duplicate lexical adjudication')


def annotation(words, indices):
    return dict(text=' '.join(words[i] for i in indices), runs=indices)


def apply(row):
    lex = row['lexical']
    lex['explanations_pt'] = []
    row['editorial'] = []
    identifier = row['id']
    decision = DECISIONS.get(identifier)
    if decision is None:
        return
    src = row['source']
    words = [r['text'] for r in src['runs']]
    if (src['pdf_sha256'] != DATA['source_sha256'] or words != decision['expected_runs']
            or lex['headword'] != decision['headword']
            or src['pdf_pages'][0] != decision['pdf_page']
            or src['printed_pages'][0] != decision['printed_page']):
        raise ValueError('Stale lexical decision: '+identifier)
    record = dict(reviewer=DATA['reviewer'], recorded_on=DATA['recorded_on'],
                  justification=decision['justification'], decision_id=identifier)
    row['editorial'].append(record)
    if 'gender' in decision:
        lex['gender'] = decision['gender']
    if 'explanation' in decision:
        ids = decision['explanation']
        explanation = annotation(words, ids)
        # Remove the old parser attachment, retaining the printed wording once.
        sense, = [s for s in lex['senses'] if set(ids).issubset(s['runs'])]
        sense['explanations_pt'].remove(explanation['text'])
        sense['runs'] = [j for j in sense['runs'] if j not in ids]
        lex['explanations_pt'].append(explanation)
        if 'interpretation' in decision:
            record['interpretation'] = deepcopy(decision['interpretation'])

    # A corrected link carries the ID of the owner of its printed run indices.
    for origin, other in DECISIONS.items():
        move = other.get('reassign')
        if not move:
            continue
        j, k = move['runs']
        if origin == identifier:
            record['reassigned_to'] = move['owner_id']
            record['runs'] = [j,k]
            lex['forms'] = [x for x in lex['forms'] if x['run'] != j]
            lex['examples'] = [x for x in lex['examples'] if x['runs'][0] != j]
            lex['relations'] = [x for x in lex['relations'] if x['runs'] != [j]]
        if move['owner_id'] == identifier:
            original = other['expected_runs']
            lex['relations'].append(dict(kind='related_lexeme',status='confirmed',
                source_entry_id=origin,source_text=original[j],gloss_pt=original[k],
                runs=[j,k],target_id=move['target_id']))

    for rule in decision.get('forms', []):
        j = rule['run']
        form, = [x for x in lex['forms'] if x['run']==j]
        form.update(kind=rule['kind'],status='confirmed')
        for key in ('gender','target_id','evidence'):
            if key in rule:
                form[key] = deepcopy(rule[key])
        # These are reviewed forms, not example sentences.
        lex['examples'] = [p for p in lex['examples'] if p['runs'][0]!=j]
        lex['relations'] = [r for r in lex['relations'] if r['runs'] != [j]]
        if 'target_id' in rule:
            lex['relations'].append(dict(kind=rule['kind'], status='confirmed',
                source_text=words[j],runs=[j],target_id=rule['target_id']))
        if 'annotation' in rule:
            idx = rule['annotation']
            form['annotation_pt'] = annotation(words,[idx])
            lex['notes'] = [n for n in lex['notes'] if n['runs'] != [idx]]
        if 'usage' in rule:
            if form.pop('gloss_runs') != [rule['usage']]:
                raise ValueError('Unexpected usage note span')
            del form['gloss_pt']
            form['usage_notes_pt'] = [annotation(words,[rule['usage']])]
    if 'analysis' in decision:
        row['analysis'].append(dict(deepcopy(decision['analysis']),author=DATA['reviewer'],
                                    status='reviewed'))
