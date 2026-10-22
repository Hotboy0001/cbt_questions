import json

data = json.load(open('scripts/ss1_selected_cands.json', encoding='utf-8'))
for subj, qlist in data.items():
    print(f"=== {subj} ===")
    for q in qlist:
        print(f"('{q['id']}', '{q['target_dist_key']}', \"{q['target_dist_text']}\"), # Q: {q['question_text'][:50]}... | Corr: {q['correct_text'][:40]}... (+{len(q['correct_text']) - len(q['target_dist_text'])}c)")
