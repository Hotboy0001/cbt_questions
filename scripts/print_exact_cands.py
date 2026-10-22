import json

cands = json.load(open('scripts/ss1_selected_cands.json', encoding='utf-8'))
for subj, qlist in cands.items():
    print(f"{subj}:")
    for q in qlist:
        print(f"  {q['id']}: target_key={q['target_dist_key']}, corr_key={q['correct_option']}")
