import json
cands = json.load(open('scripts/ss1_selected_cands.json', encoding='utf-8'))
for subj, qlist in cands.items():
    print(f"=== {subj} ({len(qlist)}) ===")
    for q in qlist:
        c_len = len(q['correct_text'])
        d_len = len(q['target_dist_text'])
        print(f"{q['id']}: Corr={q['correct_option']}({c_len}c) Dist={q['target_dist_key']}({d_len}c) - Diff: +{c_len - d_len}c")
        print(f"   Q: {q['question_text']}")
        print(f"   Corr: {q['correct_text']}")
        print(f"   Dist: {q['target_dist_text']}")
