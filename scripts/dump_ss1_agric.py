import json

with open('data/curriculum.json', 'r', encoding='utf-8') as f:
    cur = json.load(f)

for r in cur:
    if r['class'] == 'SS1' and r['subject'] == 'Agricultural Science' and r['term'] == 'First Term':
        print(f"Week {r['week_number']} (Teachable: {r['has_teachable_content']})")
        print(f"  Main Topic: {r['main_topic']}")
        print(f"  Subtopics: {r['subtopics']}")
        print(f"  Original: {r['original_wording'][:150]}...")
