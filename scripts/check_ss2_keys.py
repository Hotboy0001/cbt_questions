import json
from collections import Counter

with open('data/question_bank_ss2.json', 'r', encoding='utf-8') as f:
    bank = json.load(f)

print(f"Total subjects in SS2: {len(bank)}")
overall_keys = Counter()

for subj, qlist in bank.items():
    counts = Counter(q['correct_option'] for q in qlist)
    overall_keys.update(counts)
    total = len(qlist)
    breakdown = ", ".join(f"{k}: {counts.get(k, 0)} ({counts.get(k, 0)/total*100:.1f}%)" for k in ['A', 'B', 'C', 'D'])
    print(f"{subj:35s} ({total:2d} Qs) -> {breakdown}")

print("\n=== OVERALL SS2 ANSWER KEY DISTRIBUTION ===")
total_all = sum(overall_keys.values())
for k in ['A', 'B', 'C', 'D']:
    print(f"Option {k}: {overall_keys[k]} ({overall_keys[k]/total_all*100:.2f}%)")
