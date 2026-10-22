import json

data = json.load(open('scripts/distractor_audit_raw.json', encoding='utf-8'))
long_d = data['long_distractors']
qual_d = data['qualifier_distractors']

# Combine all question IDs that appear in long_d or qual_d
all_qids = sorted(list(set([x['id'] for x in long_d] + [x['id'] for x in qual_d])))
print(f"Total unique questions with long distractors or qualifiers: {len(all_qids)}")

# Let's inspect each question and filter those where distractors are unnatural, padded, or comically extreme
banks = {
    'SS1': json.load(open('data/question_bank_ss1.json', encoding='utf-8')),
    'SS2': json.load(open('data/question_bank_ss2.json', encoding='utf-8')),
    'SS3': json.load(open('data/question_bank_ss3.json', encoding='utf-8'))
}

suspicious_items = []

for qid in all_qids:
    cl = qid.split('_')[1]
    bank = banks[cl]
    for subj, qlist in bank.items():
        for q in qlist:
            if q['id'] == qid:
                # Check options
                has_suspicious = False
                correct_key = q['correct_option']
                for k, opt_text in q['options'].items():
                    if k == correct_key:
                        continue
                    words = opt_text.split()
                    # Check if excessive length or extreme phrasing
                    if len(words) >= 12 or any(w in opt_text.lower() for w in [
                        'statutory', 'unprecedented', 'exclusively', 'strictly', 'completely',
                        'permanent', 'immediate', 'absolute', 'brigade', 'subterranean',
                        'bullion', 'vigilante', 'paramilitary', 'infantry', 'lysis',
                        'photovoltaic', 'cowrie', 'expropriat', 'disarmament', 'instantaneously'
                    ]):
                        has_suspicious = True
                        break
                if has_suspicious:
                    suspicious_items.append({
                        'id': qid,
                        'class': cl,
                        'subject': subj,
                        'week': q.get('source_week'),
                        'topic': q.get('exact_source_topic'),
                        'stem': q['question_text'],
                        'options': q['options'],
                        'correct': q['correct_option']
                    })

print(f"Total suspicious questions needing review: {len(suspicious_items)}")
with open('scripts/suspicious_distractors.json', 'w', encoding='utf-8') as f:
    json.dump(suspicious_items, f, indent=2)
print("Saved to scripts/suspicious_distractors.json")
