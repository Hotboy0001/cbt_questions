import json

with open('scripts/ss2_selected_cands.json', 'r', encoding='utf-8') as f:
    cands = json.load(f)

with open('scripts/ss2_candidates_detailed.txt', 'w', encoding='utf-8') as out:
    for subj, qlist in cands.items():
        out.write(f"\n==================== {subj} ({len(qlist)}) ====================\n")
        for q in qlist:
            out.write(f"\nID: {q['id']}\n")
            out.write(f"Question: {q['question_text']}\n")
            out.write(f"Correct [{q['correct_option']}]: {q['correct_text']} (len: {len(q['correct_text'])})\n")
            out.write(f"Target Distractor [{q['target_dist_key']}]: {q['target_dist_text']} (len: {len(q['target_dist_text'])})\n")
            out.write("All Options:\n")
            for k, v in q['all_options'].items():
                marker = " [CORRECT]" if k == q['correct_option'] else (" [TARGET]" if k == q['target_dist_key'] else "")
                out.write(f"  {k}: {v} (len: {len(v)}){marker}\n")

print("Wrote scripts/ss2_candidates_detailed.txt")
