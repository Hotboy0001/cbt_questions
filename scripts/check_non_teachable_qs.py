import json

with open('data/curriculum.json', 'r', encoding='utf-8') as f:
    curr = json.load(f)

# build set of (class, subject, week_number) that are teachable
teachable_set = set()
for r in curr:
    if r.get('has_teachable_content'):
        w_start = r.get('week_start')
        w_end = r.get('week_end')
        for w in range(w_start, w_end + 1):
            teachable_set.add((r['class'], r['subject'], w))

with open('data/question_bank_ss1.json', 'r', encoding='utf-8') as f:
    ss1 = json.load(f)
with open('data/question_bank_ss2.json', 'r', encoding='utf-8') as f:
    ss2 = json.load(f)
with open('data/question_bank_ss3.json', 'r', encoding='utf-8') as f:
    ss3 = json.load(f)

banks = {'SS1': ss1, 'SS2': ss2, 'SS3': ss3}

non_teachable = []
for cls, bank in banks.items():
    for subj, qlist in bank.items():
        for q in qlist:
            sw = q.get('source_week')
            try:
                sw_int = int(sw)
                if (cls, subj, sw_int) not in teachable_set:
                    non_teachable.append((q['id'], cls, subj, sw, q.get('exact_source_topic'), q.get('question_text')))
            except Exception:
                # ranged week
                pass

print(f"Total questions mapped to non-teachable weeks currently: {len(non_teachable)}")
for nt in non_teachable:
    print(f"  - {nt[0]} ({nt[1]} {nt[2]} Wk {nt[3]}): {nt[4]}")
