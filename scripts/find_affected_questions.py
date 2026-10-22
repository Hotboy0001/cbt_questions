import json

with open('data/question_bank_ss1.json', 'r', encoding='utf-8') as f:
    ss1 = json.load(f)
with open('data/question_bank_ss2.json', 'r', encoding='utf-8') as f:
    ss2 = json.load(f)
with open('data/question_bank_ss3.json', 'r', encoding='utf-8') as f:
    ss3 = json.load(f)

excluded_checks = [
    ('SS2', 'Digital Technologies', [1]),
    ('SS3', 'English Language', [2]),
    ('SS3', 'General Mathematics', [1]),
    ('SS3', 'Citizenship and Heritage Studies', [1]),
    ('SS3', 'Digital Technologies', [1]),
    ('SS3', 'Chemistry', [5, 8, 9, 10]),
    ('SS3', 'Literature in English', [12]),
    ('SS3', 'Marketing', [5, 13, 14]),
    ('SS3', 'Economics', [5, 13, 14])
]

banks = {'SS1': ss1, 'SS2': ss2, 'SS3': ss3}

total_affected = 0
for cls, subj, wks in excluded_checks:
    bank = banks[cls].get(subj, [])
    matching_qs = []
    for q in bank:
        sw = q.get('source_week')
        try:
            sw_int = int(sw)
            if sw_int in wks:
                matching_qs.append(q)
        except Exception:
            if str(sw) in [str(w) for w in wks]:
                matching_qs.append(q)
    print(f"\n{cls} {subj} (Weeks {wks}): {len(matching_qs)} questions found!")
    total_affected += len(matching_qs)
    for mq in matching_qs:
        print(f"   - {mq['id']}: Wk {mq.get('source_week')} | Topic: {repr(mq.get('exact_source_topic'))} | Q: {mq.get('question_text')[:50]}...")

print(f"\nTOTAL AFFECTED QUESTIONS: {total_affected}")

# Also check SS3 Government Weeks 1-2 and SS3 Literature Week 1 (mixed rows)
print("\n--- Checking Mixed Rows ---")
gov_bank = banks['SS3'].get('Government', [])
for q in gov_bank:
    sw = str(q.get('source_week'))
    if '1' in sw or '2' in sw:
        print(f"Gov Q: {q['id']} | Wk {sw} | Topic: {repr(q.get('exact_source_topic'))}")

lit_bank = banks['SS3'].get('Literature in English', [])
for q in lit_bank:
    sw = str(q.get('source_week'))
    if sw == '1':
        print(f"Lit Q: {q['id']} | Wk {sw} | Topic: {repr(q.get('exact_source_topic'))}")
