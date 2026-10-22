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

ss2_targets = {
    'Biology': 7, 'Chemistry': 10, 'Physics': 9, 'English Language': 3,
    'Literature in English': 15, 'Christian Religious Studies': 20,
    'Citizenship and Heritage Studies': 13, 'Government': 14, 'Geography': 6,
    'Economics': 9, 'Financial Accounting': 13, 'Commerce': 15, 'Marketing': 11,
    'Digital Technologies': 7
}

ss3_targets = {
    'Biology': 4, 'Chemistry': 10, 'Physics': 15, 'Agricultural Science': 11,
    'English Language': 8, 'Literature in English': 14,
    'Christian Religious Studies': 12, 'Citizenship and Heritage Studies': 12,
    'Government': 15, 'Geography': 11, 'Economics': 12, 'Financial Accounting': 13,
    'Commerce': 14, 'Marketing': 14, 'Digital Technologies': 8
}

cands2 = get_candidates('data/question_bank_ss2.json', ss2_targets)
total2 = sum(len(v) for v in cands2.values())
print(f"SS2 total selected candidates: {total2}")
with open('scripts/ss2_selected_cands.json', 'w', encoding='utf-8') as f:
    json.dump(cands2, f, indent=2)

cands3 = get_candidates('data/question_bank_ss3.json', ss3_targets)
total3 = sum(len(v) for v in cands3.values())
print(f"SS3 total selected candidates: {total3}")
with open('scripts/ss3_selected_cands.json', 'w', encoding='utf-8') as f:
    json.dump(cands3, f, indent=2)
