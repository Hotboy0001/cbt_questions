import json

with open('data/question_bank_ss3.json', 'r', encoding='utf-8') as f:
    ss3 = json.load(f)

print("--- SS3 GOVERNMENT WEEKS 1-2 QUESTIONS ---")
for q in ss3.get('Government', []):
    if q['id'] in ['Q_SS3_GOV_001', 'Q_SS3_GOV_002', 'Q_SS3_GOV_003', 'Q_SS3_GOV_004']:
        print(f"ID: {q['id']} | Wk: {q['source_week']} | Topic: {q['exact_source_topic']}")
        print(f"Text: {q['question_text']}")
        print(f"Options: {q['options']}")
        print(f"Key: {q['correct_option']}\n")

print("--- SS3 LITERATURE WEEK 1 QUESTIONS ---")
for q in ss3.get('Literature in English', []):
    if q['id'] in ['Q_SS3_LIT_001', 'Q_SS3_LIT_002', 'Q_SS3_LIT_003', 'Q_SS3_LIT_004']:
        print(f"ID: {q['id']} | Wk: {q['source_week']} | Topic: {q['exact_source_topic']}")
        print(f"Text: {q['question_text']}")
        print(f"Options: {q['options']}")
        print(f"Key: {q['correct_option']}\n")
