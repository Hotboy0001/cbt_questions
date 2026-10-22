import json
import sys
sys.path.append('.')
import scripts.generate_rebuilt_questions as grq

def rebalance_keys(qlist, target_counts):
    """
    Given a list of question dicts and target key counts e.g. {'A':9, 'B':9, 'C':9, 'D':9},
    swap options so that each question's correct_option matches the target distribution.
    """
    # Create target list
    target_keys = []
    for k, count in target_counts.items():
        target_keys.extend([k] * count)
    
    assert len(target_keys) == len(qlist), f"Target keys count {len(target_keys)} != qlist len {len(qlist)}"
    
    for i, q in enumerate(qlist):
        desired_key = target_keys[i]
        curr_key = q['correct_option']
        if desired_key != curr_key:
            # Swap options curr_key and desired_key
            curr_text = q['options'][curr_key]
            desired_text = q['options'][desired_key]
            q['options'][desired_key] = curr_text
            q['options'][curr_key] = desired_text
            q['correct_option'] = desired_key

# 1. SS1 Agric (27 questions to rebuild)
# Needed: {'A': 6, 'B': 8, 'C': 8, 'D': 5}
rebalance_keys(grq.ss1_agric_rebuilt, {'A': 6, 'B': 8, 'C': 8, 'D': 5})

# 2. SS2 Agric (36 questions to rebuild)
# Needed: {'A': 9, 'B': 9, 'C': 9, 'D': 9}
rebalance_keys(grq.ss2_agric_rebuilt, {'A': 9, 'B': 9, 'C': 9, 'D': 9})

# 3. SS2 DGT (4 questions to rebuild)
# Needed: {'A': 1, 'B': 1, 'C': 1, 'D': 1}
rebalance_keys(grq.ss2_dgt_rebuilt, {'A': 1, 'B': 1, 'C': 1, 'D': 1})

# Now apply to question_bank_ss1.json
with open('data/question_bank_ss1.json', 'r', encoding='utf-8') as f:
    bank_ss1 = json.load(f)

# Replace SS1 Agric questions
ss1_agric_map = {q['id']: q for q in grq.ss1_agric_rebuilt}
new_ss1_agric = []
for q in bank_ss1['Agricultural Science']:
    if q['id'] in ss1_agric_map:
        new_ss1_agric.append(ss1_agric_map[q['id']])
    else:
        new_ss1_agric.append(q)
bank_ss1['Agricultural Science'] = new_ss1_agric

with open('data/question_bank_ss1.json', 'w', encoding='utf-8') as f:
    json.dump(bank_ss1, f, indent=2, ensure_ascii=False)

# Now apply to question_bank_ss2.json
with open('data/question_bank_ss2.json', 'r', encoding='utf-8') as f:
    bank_ss2 = json.load(f)

# Replace entire SS2 Agric bank
bank_ss2['Agricultural Science'] = grq.ss2_agric_rebuilt

# Replace SS2 DGT questions 029-032
ss2_dgt_map = {q['id']: q for q in grq.ss2_dgt_rebuilt}
new_ss2_dgt = []
for q in bank_ss2['Digital Technologies']:
    if q['id'] in ss2_dgt_map:
        new_ss2_dgt.append(ss2_dgt_map[q['id']])
    else:
        new_ss2_dgt.append(q)
bank_ss2['Digital Technologies'] = new_ss2_dgt

with open('data/question_bank_ss2.json', 'w', encoding='utf-8') as f:
    json.dump(bank_ss2, f, indent=2, ensure_ascii=False)

print("Successfully applied rebuilt questions to JSON files!")
