import json

data = json.load(open('scripts/ss2_selected_cands.json', encoding='utf-8'))
print("ss2_expansions = {")
for subj, qlist in data.items():
    print(f"    # === {subj} ({len(qlist)}) ===")
    for q in qlist:
        c_len = len(q['correct_text'])
        t_len = len(q['target_dist_text'])
        print(f"    '{q['id']}': \"\", # Diff +{c_len - t_len}c | Target({q['target_dist_key']}): '{q['target_dist_text']}' | Corr({q['correct_option']}): '{q['correct_text']}'")
print("}")
