import json

for cl in ['ss1', 'ss2', 'ss3']:
    bank = json.load(open(f'data/question_bank_{cl}.json', encoding='utf-8'))
    for s, ql in bank.items():
        for q in ql:
            stem = q['question_text'].lower()
            if any(term in stem for term in ['phototropic', 'curvature', 'mediates', 'apices', 'subterranean', 'lysis']):
                print(f"[{q['id']} ({cl.upper()} {s} Wk {q.get('source_week')})]: {q['question_text']}")
                for k, v in q['options'].items():
                    mark = ' [*CORRECT*]' if k == q['correct_option'] else ''
                    print(f"   {k}: {v}{mark}")
                print()
