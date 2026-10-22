import json

bank1 = json.load(open('data/question_bank_ss1.json', encoding='utf-8'))

candidates = []
for subj in ['Christian Religious Studies', 'Citizenship and Heritage Studies', 'Government', 'Geography', 'Economics', 'Financial Accounting', 'Commerce', 'Marketing', 'Digital Technologies']:
    for q in bank1[subj]:
        opts = q['options']
        ck = q['correct_option']
        lens = {k: len(v.strip()) for k, v in opts.items()}
        m = max(lens.values())
        lk = [k for k, v in lens.items() if v == m]
        if len(lk) == 1 and lk[0] == ck:
            candidates.append((subj, q['id'], q['question_text'], ck, opts[ck], {k: v for k, v in opts.items() if k != ck}))

print(f"Total candidate questions in SS1 target subjects: {len(candidates)}")
with open('scripts/ss1_candidates.json', 'w', encoding='utf-8') as f:
    json.dump(candidates, f, indent=2)
