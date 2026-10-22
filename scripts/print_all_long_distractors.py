import json

data = json.load(open('scripts/distractor_audit_raw.json', encoding='utf-8'))
long_d = data['long_distractors']

print(f"Total long distractors (>= 12 words): {len(long_d)}")

# Print all long distractors grouped by class
for cl in ['SS1', 'SS2', 'SS3']:
    items = [x for x in long_d if x['class'] == cl]
    print(f"\n==================== {cl} ({len(items)} items) ====================")
    for it in items:
        print(f"[{it['id']} ({it['subject']}) {it['opt_key']} ({it['word_count']} words)]: {it['text']}")
