import json

bank = json.load(open('data/question_bank_ss1.json', encoding='utf-8'))
for subj, qlist in bank.items():
    keys = {'A':0, 'B':0, 'C':0, 'D':0}
    for q in qlist:
        keys[q['correct_option']] += 1
    print(f"{subj:32s}: {len(qlist)} Qs | {keys}")
