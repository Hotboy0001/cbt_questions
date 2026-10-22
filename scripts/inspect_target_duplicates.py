import json

b1 = json.load(open('data/question_bank_ss1.json', encoding='utf-8'))
b2 = json.load(open('data/question_bank_ss2.json', encoding='utf-8'))
b3 = json.load(open('data/question_bank_ss3.json', encoding='utf-8'))

qmap = {}
for cl, b in [('SS1', b1), ('SS2', b2), ('SS3', b3)]:
    for s, ql in b.items():
        for q in ql:
            qmap[q['id']] = q

ids_to_check = [
    'Q_SS1_ENG_001', 'Q_SS2_ENG_022',
    'Q_SS1_ENG_004', 'Q_SS2_ENG_021',
    'Q_SS1_ENG_020', 'Q_SS1_ENG_023', 'Q_SS2_ENG_002',
    'Q_SS1_CHS_006', 'Q_SS2_CHS_001',
    'Q_SS2_CHS_029', 'Q_SS3_CHS_018',
    'Q_SS2_GOV_018', 'Q_SS3_GOV_004',
    'Q_SS2_MKT_027', 'Q_SS3_MKT_026'
]

for qid in ids_to_check:
    q = qmap[qid]
    print(f"[{q['id']}] ({q['class']} {q['subject']} Wk {q['source_week']}: {q['exact_source_topic']})")
    print("  Stem:", q['question_text'])
    print("  Opts:", q['options'])
    print("  Key:", q['correct_option'], "->", q['options'][q['correct_option']])
    print("  Exp:", q['short_teacher_explanation'])
    print("-" * 60)
