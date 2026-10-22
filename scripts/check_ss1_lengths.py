import json
import sys
sys.path.append('.')
import scripts.build_ss1_balanced as b

cands = json.load(open('scripts/ss1_selected_cands.json', encoding='utf-8'))
for subj, qlist in cands.items():
    for q in qlist:
        qid = q['id']
        corr = q['correct_text']
        if qid not in b.expansions:
            print(f"Missing {qid}")
            continue
        exp = b.expansions[qid]
        if len(exp) < len(corr):
            print(f"Short in {qid}: exp={len(exp)}c, corr={len(corr)}c (diff: {len(corr)-len(exp)}c). Corr: '{corr}'")
