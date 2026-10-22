import json

with open("scripts/audit_findings.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Total flagged distractors: {len(data['flagged_distractors'])}")
for idx, item in enumerate(data['flagged_distractors'], 1):
    print(f"{idx}. {item['id']} ({item['class']} - {item['subject']})")
    for r in item['reasons']:
        print(f"   {r}")
