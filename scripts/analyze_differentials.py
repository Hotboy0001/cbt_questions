import json
from collections import defaultdict

for cls, path in [('SS1', 'data/question_bank_ss1.json'), ('SS2', 'data/question_bank_ss2.json'), ('SS3', 'data/question_bank_ss3.json')]:
    bank = json.load(open(path, encoding='utf-8'))
    print(f"=== {cls} Questions with Longest Correct Option ===")
    for subj, qlist in bank.items():
        count = 0
        samples = []
        for q in qlist:
            opts = q['options']
            ck = q['correct_option']
            lens = {k: len(v.strip()) for k, v in opts.items()}
            m = max(lens.values())
            lk = [k for k, v in lens.items() if v == m]
            if len(lk) == 1 and lk[0] == ck:
                count += 1
                diff = lens[ck] - max([v for k, v in lens.items() if k != ck])
                samples.append((diff, q['id'], q['question_text'], opts[ck]))
        samples.sort(reverse=True)
        print(f"  {subj:30s}: {count:2d}/{len(qlist):2d} (top diff: +{samples[0][0]} chars on {samples[0][1]} if samples else 0)")
