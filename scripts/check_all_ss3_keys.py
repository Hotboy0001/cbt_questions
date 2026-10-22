import json

bank = json.load(open('data/question_bank_ss3.json', encoding='utf-8'))
overall = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
total_qs = 0

print(f"{'Subject':32s}: Total | {'A':4s} {'B':4s} {'C':4s} {'D':4s}")
print("-" * 55)
for subj, qlist in bank.items():
    keys = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
    for q in qlist:
        keys[q['correct_option']] += 1
        overall[q['correct_option']] += 1
    total_qs += len(qlist)
    print(f"{subj:32s}: {len(qlist):5d} | {keys['A']:4d} {keys['B']:4d} {keys['C']:4d} {keys['D']:4d}")

print("-" * 55)
print(f"{'OVERALL SS3':32s}: {total_qs:5d} | {overall['A']:4d} {overall['B']:4d} {overall['C']:4d} {overall['D']:4d}")
for k in ['A', 'B', 'C', 'D']:
    pct = (overall[k] / total_qs) * 100
    print(f"  Option {k}: {overall[k]}/{total_qs} ({pct:.2f}%)")
