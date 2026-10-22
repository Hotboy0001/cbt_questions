import json

for name, path in [('SS1', 'scripts/ss1_selected_cands.json'), ('SS2', 'scripts/ss2_selected_cands.json'), ('SS3', 'scripts/ss3_selected_cands.json')]:
    data = json.load(open(path, encoding='utf-8'))
    count = 0
    for subj, qlist in data.items():
        for q in qlist:
            count += 1
            assert q['target_dist_key'] != q['correct_option'], f"Error in {q['id']}"
    print(f"{name}: {count} candidates verified - target_dist_key is guaranteed different from correct_option!")
