import json

with open('data/curriculum.json', 'r', encoding='utf-8') as f:
    cur = json.load(f)

def dump_subject(cls, subj):
    print(f"==================================================")
    print(f"CURRICULUM: {cls} {subj} (First Term)")
    print(f"==================================================")
    for r in cur:
        if r['class'] == cls and r['subject'] == subj and r['term'] == 'First Term':
            print(f"\n--- Week {r['week_display']} (Teachable: {r['has_teachable_content']}) ---")
            print(f"Main Topic: {r['main_topic']}")
            print(f"Subtopics: {r['subtopics']}")
            print(f"Original wording:\n{r['original_wording']}")

dump_subject('SS1', 'Agricultural Science')
dump_subject('SS2', 'Agricultural Science')
dump_subject('SS2', 'Digital Technologies')
