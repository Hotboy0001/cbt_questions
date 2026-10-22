import json

data = json.load(open('data/semantic_curriculum_audit.json', encoding='utf-8'))
items = data.get('flagged_items', [])

print(f"Total items in audit: {len(items)}")

# Summary by class and subject
counts = {}
for it in items:
    k = f"{it['class']} - {it['subject']}"
    counts[k] = counts.get(k, 0) + 1

for k, c in sorted(counts.items()):
    print(f"{k}: {c}")

with open('scripts/all_flagged_207.json', 'w', encoding='utf-8') as f:
    json.dump(items, f, indent=2)
print("Saved items to scripts/all_flagged_207.json")
