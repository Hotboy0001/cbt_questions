import json
import sys
sys.path.append('.')
import scripts.balance_ss1 as b

bank = json.load(open('data/question_bank_ss1.json', encoding='utf-8'))
all_qs = {}
for subj, qlist in bank.items():
    for q in qlist:
        all_qs[q['id']] = q

for qid, (k, text) in b.ss1_replacements.items():
    q = all_qs.get(qid)
    if not q:
        print(f"Missing QID {qid}")
        continue
    if k == q['correct_option']:
        # find non-correct key
        other_keys = [x for x in ['A', 'B', 'C', 'D'] if x != q['correct_option']]
        print(f"Collision in {qid}: {k} is correct! Correct text: '{q['options'][k]}'. Suggest using {other_keys[0]}: '{q['options'][other_keys[0]]}'")
