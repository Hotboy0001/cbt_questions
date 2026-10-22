import json

data = json.load(open('scripts/ss2_selected_cands.json', encoding='utf-8'))
for subj, qlist in data.items():
    print(f"=== {subj} ({len(qlist)}) ===")
    for q in qlist[:3]:
        print(f"  {q['id']}: target_key={q['target_dist_key']} ('{q['target_dist_text']}') | corr={q['correct_option']} ('{q['correct_text']}') (+{len(q['correct_text']) - len(q['target_dist_text'])}c)")
