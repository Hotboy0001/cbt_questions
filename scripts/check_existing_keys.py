import json

bank1 = json.load(open('data/question_bank_ss1.json', encoding='utf-8'))
bank2 = json.load(open('data/question_bank_ss2.json', encoding='utf-8'))

for name, qlist in [
    ('SS1 Agric (existing 35)', bank1['Agricultural Science']),
    ('SS2 Agric (existing 36)', bank2['Agricultural Science']),
    ('SS2 DGT (existing 32)', bank2['Digital Technologies'])
]:
    keys = {'A':0, 'B':0, 'C':0, 'D':0}
    for q in qlist:
        keys[q['correct_option']] += 1
    print(f"{name}: {keys}")
