import json

def get_candidates(bank_path, target_excess_map):
    with open(bank_path, 'r', encoding='utf-8') as f:
        bank = json.load(f)
    
    result = {}
    for subj, num_to_adjust in target_excess_map.items():
        if num_to_adjust <= 0:
            continue
        qlist = bank.get(subj, [])
        cands = []
        for q in qlist:
            opts = q['options']
            ck = q['correct_option']
            lens = {k: len(v.strip()) for k, v in opts.items()}
            m = max(lens.values())
            lk = [k for k, v in lens.items() if v == m]
            if len(lk) == 1 and lk[0] == ck:
                # pick a distractor to expand (e.g. the second longest or longest distractor)
                dist_keys = [k for k in ['A', 'B', 'C', 'D'] if k != ck]
                dist_lens = [(len(opts[k].strip()), k) for k in dist_keys]
                dist_lens.sort(reverse=True)
                best_dist_key = dist_lens[0][1]
                cands.append({
                    'id': q['id'],
                    'question_text': q['question_text'],
                    'correct_option': ck,
                    'correct_text': opts[ck],
                    'target_dist_key': best_dist_key,
                    'target_dist_text': opts[best_dist_key],
                    'all_options': opts
                })
        result[subj] = cands[:num_to_adjust]
    return result

ss1_targets = {
    'Physics': 2, 'Literature in English': 2, 'Christian Religious Studies': 8,
    'Citizenship and Heritage Studies': 10, 'Government': 9, 'Geography': 7,
    'Economics': 5, 'Financial Accounting': 6, 'Commerce': 7, 'Marketing': 9,
    'Digital Technologies': 10
}

cands1 = get_candidates('data/question_bank_ss1.json', ss1_targets)
total1 = sum(len(v) for v in cands1.values())
print(f"SS1 total selected candidates: {total1}")
with open('scripts/ss1_selected_cands.json', 'w', encoding='utf-8') as f:
    json.dump(cands1, f, indent=2)
