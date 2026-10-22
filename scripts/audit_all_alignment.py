import json
import re

with open('data/curriculum.json', 'r', encoding='utf-8') as f:
    curriculum_records = json.load(f)

# Build a lookup: (class, subject, term) -> map of week_num -> curriculum_record
curr_lookup = {}
for r in curriculum_records:
    if r['term'] != 'First Term':
        continue
    key = (r['class'], r['subject'])
    if key not in curr_lookup:
        curr_lookup[key] = {}
    
    # Store by week_start to week_end
    w_start = r.get('week_start', r['week_number'])
    w_end = r.get('week_end', r['week_number'])
    for w in range(w_start, w_end + 1):
        curr_lookup[key][w] = r

def normalize(text):
    return re.sub(r'[^a-z0-9]', '', str(text).lower())

def audit_curriculum_alignment():
    banks = [
        ('SS1', 'data/question_bank_ss1.json'),
        ('SS2', 'data/question_bank_ss2.json'),
        ('SS3', 'data/question_bank_ss3.json')
    ]

    total_checked = 0
    mismatches = []
    
    for cls, path in banks:
        with open(path, 'r', encoding='utf-8') as f:
            bank = json.load(f)
        
        for subj, questions in bank.items():
            key = (cls, subj)
            subj_weeks = curr_lookup.get(key, {})
            
            for q in questions:
                total_checked += 1
                qid = q['id']
                sw = q['source_week']
                topic = q['exact_source_topic']
                
                # Check 1: Is this week in curriculum?
                if isinstance(sw, str) and '-' in sw:
                    parts = [int(p.strip()) for p in sw.split('-')]
                    sw_check = parts[0]
                else:
                    sw_check = int(sw)
                
                if sw_check not in subj_weeks:
                    mismatches.append({
                        'id': qid, 'class': cls, 'subject': subj, 'week': sw,
                        'reason': f"Week {sw} not in First Term curriculum for {cls} {subj}"
                    })
                    continue
                
                r = subj_weeks[sw_check]
                # Check 2: Is it marked teachable?
                if not r['has_teachable_content']:
                    mismatches.append({
                        'id': qid, 'class': cls, 'subject': subj, 'week': sw,
                        'reason': f"Week {sw} is marked NON-TEACHABLE in curriculum ({r['main_topic']})"
                    })
                    continue
                
                # Check 3: Does topic label match main_topic, subtopics, or original_wording?
                norm_q_topic = normalize(topic)
                norm_main = normalize(r['main_topic'])
                norm_subs = [normalize(s) for s in r['subtopics']]
                norm_orig = normalize(r['original_wording'])
                
                # Check if norm_q_topic is contained in or contains main/subs/orig
                matched = False
                if norm_q_topic in norm_main or norm_main in norm_q_topic:
                    matched = True
                elif any(norm_q_topic in s or s in norm_q_topic for s in norm_subs):
                    matched = True
                elif norm_q_topic in norm_orig:
                    matched = True
                
                # Also check common abbreviations / keywords
                q_words = [w for w in re.split(r'[^a-z0-9]', topic.lower()) if len(w) > 3]
                target_text = (r['main_topic'] + ' ' + ' '.join(r['subtopics']) + ' ' + r['original_wording']).lower()
                word_matches = sum(1 for w in q_words if w in target_text)
                if q_words and (word_matches / len(q_words)) >= 0.5:
                    matched = True

                if not matched:
                    mismatches.append({
                        'id': qid, 'class': cls, 'subject': subj, 'week': sw,
                        'q_topic': topic,
                        'curr_main': r['main_topic'].replace('\n', ' '),
                        'reason': f"Topic mismatch: question has '{topic}', curriculum has '{r['main_topic'].replace(chr(10), ' ')}'"
                    })

    print(f"Total questions checked: {total_checked}")
    print(f"Total curriculum mismatches: {len(mismatches)}")
    
    # Group by class & subject
    grouped = {}
    for m in mismatches:
        k = (m['class'], m['subject'])
        grouped.setdefault(k, []).append(m)
        
    for (c, s), m_list in grouped.items():
        print(f"\n--- {c} {s}: {len(m_list)} mismatches ---")
        for m in m_list[:8]:
            print(f"  {m['id']} (Wk {m['week']}): {m['reason']}")
        if len(m_list) > 8:
            print(f"  ... and {len(m_list) - 8} more")

if __name__ == '__main__':
    audit_curriculum_alignment()
