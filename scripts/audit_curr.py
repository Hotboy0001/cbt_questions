import json
import re

with open('data/curriculum.json', 'r', encoding='utf-8') as f:
    curr = json.load(f)

print(f"Total curriculum records: {len(curr)}")

results = []

for idx, r in enumerate(curr):
    topic = r.get('main_topic', '')
    note = r.get('status_note', '')
    has_t = r.get('has_teachable_content')
    cls = r['class']
    subj = r['subject']
    wk = r.get('week_display', str(r.get('week_number')))
    subtopics = r.get('subtopics', [])
    
    # Check topic title
    t_clean = topic.replace('\n', ' ')
    
    # Look for non-teaching patterns in topic
    patterns = [
        r'\bmid[- ]?term\b',
        r'\bexamination\b',
        r'\bexams?\b',
        r'\btest\b',
        r'\brevision\b',
        r'\breview\b',
        r'\bclosing\b',
        r'\bbreak\b',
        r'\bholiday\b',
        r'\bvacation\b'
    ]
    
    matched_patterns = []
    for pat in patterns:
        if re.search(pat, t_clean, re.IGNORECASE):
            matched_patterns.append(pat)
            
    if matched_patterns:
        results.append({
            'idx': idx,
            'class': cls,
            'subject': subj,
            'week': wk,
            'has_teachable_content': has_t,
            'topic': t_clean,
            'matched': matched_patterns,
            'subtopics': subtopics,
            'status_note': note
        })

print(f"\nTotal records with non-teaching title keywords: {len(results)}")
teachable_results = [res for res in results if res['has_teachable_content']]
print(f"Of which has_teachable_content == True: {len(teachable_results)}")

for res in teachable_results:
    print(f"[{res['idx']}] {res['class']} {res['subject']} {res['week']} | Matched: {res['matched']}")
    print(f"    Topic: {res['topic']}")
    print(f"    Subtopics: {res['subtopics']}")
    print(f"    Note: {res['status_note']}")
