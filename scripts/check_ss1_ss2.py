import json

with open('data/curriculum.json', 'r', encoding='utf-8') as f:
    curr = json.load(f)

for r in curr:
    if r['class'] in ['SS1', 'SS2'] and r.get('has_teachable_content'):
        t = r.get('main_topic', '').lower()
        if any(w in t for w in ['revis', 'review', 'exam', 'test', 'break', 'clos', 'holiday', 'vacation']):
            topic_clean = r.get('main_topic').replace('\n', ' ')
            print(f"{r['class']} {r['subject']} {r.get('week_display')}: {topic_clean}")
