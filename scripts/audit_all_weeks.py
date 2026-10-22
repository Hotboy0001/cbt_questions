import json

with open('data/curriculum.json', 'r', encoding='utf-8') as f:
    curr = json.load(f)

# Group by (class, subject)
by_cs = {}
for r in curr:
    key = (r['class'], r['subject'])
    by_cs.setdefault(key, []).append(r)

print(f"Total subjects: {len(by_cs)}")
for key in sorted(by_cs.keys()):
    records = by_cs[key]
    teachable_weeks = []
    excluded_weeks = []
    for r in records:
        w = r.get('week_display', str(r.get('week_number')))
        t = r.get('main_topic', '').replace('\n', ' ')
        if r.get('has_teachable_content'):
            teachable_weeks.append(f"{w} ({t[:25]})")
        else:
            excluded_weeks.append(f"{w} ({t[:25]})")
    print(f"\n{key[0]} {key[1]} [Total={len(records)}, Teachable={len(teachable_weeks)}, Excluded={len(excluded_weeks)}]")
    print(f"  Teachable: {', '.join(teachable_weeks)}")
    print(f"  Excluded:  {', '.join(excluded_weeks)}")
