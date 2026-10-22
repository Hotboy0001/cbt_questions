import json

with open("data/question_bank_ss1.json", "r", encoding="utf-8") as f:
    ss1 = json.load(f)
with open("data/question_bank_ss2.json", "r", encoding="utf-8") as f:
    ss2 = json.load(f)
with open("data/question_bank_ss3.json", "r", encoding="utf-8") as f:
    ss3 = json.load(f)

banks = {"SS1": ss1, "SS2": ss2, "SS3": ss3}
target_ids = [
    "Q_SS2_MTH_001", "Q_SS2_ENG_021", "Q_SS2_MTH_023", "Q_SS2_MTH_016", "Q_SS2_MTH_019",
    "Q_SS3_GEO_033", "Q_SS3_GEO_035", "Q_SS3_CHM_013", "Q_SS2_CHM_014", "Q_SS2_DGT_001",
    "Q_SS3_LIT_029", "Q_SS3_LIT_031", "Q_SS3_CHM_016", "Q_SS3_ECO_013", "Q_SS3_MKT_026",
    "Q_SS3_GEO_007", "Q_SS3_CHM_029"
]

for qid in target_ids:
    cls = qid.split("_")[1]
    bank = banks[cls]
    found = None
    for subj, qlist in bank.items():
        for q in qlist:
            if q["id"] == qid:
                found = (subj, q)
                break
        if found:
            break
    if found:
        subj, q = found
        print(f"[{qid}] ({cls} - {subj}) Correct: {q['correct_option']}")
        print(f"   Q: {q['question_text']}")
        print(f"   Correct Text: {q['options'][q['correct_option']]}")
        print(f"   Options: {q['options']}")
