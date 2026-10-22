import json

bank2 = json.load(open('data/question_bank_ss2.json', encoding='utf-8'))
for subj in ['Christian Religious Studies', 'Government', 'Commerce', 'Biology']:
    print(f'=== {subj} ===')
    count = 0
    for q in bank2[subj]:
        opts = q['options']
        ck = q['correct_option']
        lens = {k: len(v.strip()) for k, v in opts.items()}
        m = max(lens.values())
        lk = [k for k, v in lens.items() if v == m]
        if len(lk) == 1 and lk[0] == ck:
            count += 1
            if count <= 2:
                print(f"ID: {q['id']} - Q: {q['question_text']}")
                for k, v in sorted(opts.items()):
                    star = '*' if k == ck else ' '
                    print(f"  {star} {k}: ({len(v.split())} words, {len(v)} chars) {v}")
                print()
