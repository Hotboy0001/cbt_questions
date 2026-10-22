import json

for name, path in [('SS1', 'scripts/ss1_selected_cands.json'), ('SS2', 'scripts/ss2_selected_cands.json'), ('SS3', 'scripts/ss3_selected_cands.json')]:
    data = json.load(open(path, encoding='utf-8'))
    diffs = []
    for subj, qlist in data.items():
        for q in qlist:
            diffs.append(len(q['correct_text']) - len(q['target_dist_text']))
    print(f"{name}: {len(diffs)} items | Min diff: {min(diffs)} chars | Median diff: {sorted(diffs)[len(diffs)//2]} chars | Max diff: {max(diffs)} chars")
