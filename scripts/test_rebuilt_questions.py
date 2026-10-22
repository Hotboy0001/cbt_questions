import json
import sys
sys.path.append('.')
import scripts.generate_rebuilt_questions as grq

for name, qlist in [('SS1 Agric', grq.ss1_agric_rebuilt), ('SS2 Agric', grq.ss2_agric_rebuilt), ('SS2 DGT', grq.ss2_dgt_rebuilt)]:
    print(f"Checking {name}: {len(qlist)} questions")
    keys = {'A':0, 'B':0, 'C':0, 'D':0}
    longest = 0
    for q in qlist:
        assert set(q['options'].keys()) == {'A', 'B', 'C', 'D'}, f"{q['id']} options keys invalid"
        ck = q['correct_option']
        assert ck in {'A', 'B', 'C', 'D'}, f"{q['id']} invalid correct_option"
        keys[ck] += 1
        lens = {k: len(v.strip()) for k, v in q['options'].items()}
        m = max(lens.values())
        lk = [k for k, v in lens.items() if v == m]
        if len(lk) == 1 and lk[0] == ck:
            longest += 1
        for opt_k, opt_v in q['options'].items():
            low = opt_v.lower()
            assert 'all of the above' not in low and 'none of the above' not in low, f"{q['id']} has invalid all/none"
    print(f"  Keys distribution: {keys}")
    print(f"  Correct uniquely longest: {longest}/{len(qlist)} ({longest/len(qlist)*100:.1f}%)")
