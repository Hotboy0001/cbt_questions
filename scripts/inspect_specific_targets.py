import json

target_ids = [
    # Task 2 target questions
    'Q_SS1_GEO_008', 'Q_SS2_CRS_016', 'Q_SS2_DGT_006', 'Q_SS3_AGR_008', 'Q_SS3_GOV_010', 'Q_SS3_ECO_004',
    # Task 4 target questions
    'Q_SS1_MTH_015', 'Q_SS1_MTH_016', 'Q_SS2_MTH_006',
    'Q_SS1_MTH_028', 'Q_SS2_MTH_032',
    'Q_SS1_MTH_033', 'Q_SS3_MTH_005',
    'Q_SS2_PHY_031', 'Q_SS3_PHY_023'
]

banks = {
    'SS1': json.load(open('data/question_bank_ss1.json', encoding='utf-8')),
    'SS2': json.load(open('data/question_bank_ss2.json', encoding='utf-8')),
    'SS3': json.load(open('data/question_bank_ss3.json', encoding='utf-8'))
}

for qid in target_ids:
    found = False
    for cl, bank in banks.items():
        for subj, qlist in bank.items():
            for q in qlist:
                if q['id'] == qid:
                    print(f"=== {qid} ({cl} - {subj} Wk {q.get('source_week')} - {q.get('exact_source_topic')}) ===")
                    print(f"Stem: {q['question_text']}")
                    print(f"Options:")
                    for k, v in q['options'].items():
                        mark = ' [*CORRECT*]' if k == q['correct_option'] else ''
                        print(f"  {k}: {v}{mark}")
                    found = True
                    break
            if found: break
        if found: break
