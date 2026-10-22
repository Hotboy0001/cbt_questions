import json
import re

data = json.load(open('scripts/distractor_audit_raw.json', encoding='utf-8'))
long_d = data['long_distractors']
qual_d = data['qualifier_distractors']

# Let's inspect long distractors by checking if they contain absurd keywords or unnatural padding
absurd_patterns = re.compile(
    r'(brigades|subterranean|bullion|vigilante|paramilitary|infantry|combat tactics|clean the keyboard|'
    r'without printer ink|lysis of all|sterilization of all|statutory|absolute zero|unprecedented|'
    r'hoard physical|luxury foreign automobiles|excavate deep|radars|missiles|spacecraft|'
    r'drastic|instantaneous|complete cessation|elimination of all|mandatory recruitment|'
    r'completely abolish|exclusively reserved|strictly prohibit|total prohibition)',
    re.IGNORECASE
)

flagged_for_review = []
for item in long_d:
    t = item['text']
    if absurd_patterns.search(t):
        flagged_for_review.append(item)

print(f"Total long distractors flagged by pattern: {len(flagged_for_review)}")
for it in flagged_for_review[:20]:
    print(f"[{it['id']} ({it['class']} - {it['subject']}) {it['opt_key']}]: {it['text']}")
