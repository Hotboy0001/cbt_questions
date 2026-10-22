import json
import re

qualifier_words = [
    'completely', 'exclusively', 'strictly', 'absolute', 'permanent',
    'immediate', 'statutory', 'unprecedented', 'all', 'never'
]

pattern = re.compile(r'\b(' + '|'.join(qualifier_words) + r')\b', re.IGNORECASE)

long_distractors = []
qualifier_distractors = []

for cl in ['ss1', 'ss2', 'ss3']:
    bank = json.load(open(f'data/question_bank_{cl}.json', encoding='utf-8'))
    for subj, qlist in bank.items():
        for q in qlist:
            correct_key = q['correct_option']
            for opt_key, opt_text in q['options'].items():
                if opt_key == correct_key:
                    continue
                words = opt_text.split()
                if len(words) >= 12:
                    long_distractors.append({
                        'id': q['id'], 'class': cl.upper(), 'subject': subj,
                        'opt_key': opt_key, 'word_count': len(words), 'text': opt_text,
                        'stem': q['question_text'][:80]
                    })
                matches = pattern.findall(opt_text)
                if matches:
                    # filter out innocent words like 'all' if part of ordinary phrase like 'allele' or 'alley'
                    real_matches = [m for m in matches if m.lower() in qualifier_words]
                    if real_matches:
                        qualifier_distractors.append({
                            'id': q['id'], 'class': cl.upper(), 'subject': subj,
                            'opt_key': opt_key, 'matched': list(set(real_matches)),
                            'text': opt_text, 'stem': q['question_text'][:80]
                        })

print(f"Total distractors >= 12 words: {len(long_distractors)}")
print(f"Total distractors with qualifier keywords: {len(qualifier_distractors)}")

# Save to a json file for inspection
with open('scripts/distractor_audit_raw.json', 'w', encoding='utf-8') as f:
    json.dump({
        'long_distractors': long_distractors,
        'qualifier_distractors': qualifier_distractors
    }, f, indent=2)
print("Saved raw audit to scripts/distractor_audit_raw.json")
