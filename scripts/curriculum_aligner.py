"""
Curriculum Alignment and Verification Engine
Standard Height International School - Offline CBT System

Validates questions against data/curriculum.json:
- Checks (class, subject, 'First Term')
- Supports single weeks (int) and ranged weeks (e.g. '1-2')
- Asserts week has has_teachable_content == True
- Verifies exact_source_topic matches main_topic, subtopics, or original_wording
- Produces comprehensive alignment table for all 1,688 questions
"""
import json
import os
import re

def load_curriculum_lookup(curriculum_path=None):
    if curriculum_path is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        curriculum_path = os.path.join(base_dir, "data", "curriculum.json")

    with open(curriculum_path, "r", encoding="utf-8") as f:
        records = json.load(f)

    # Key: (class, subject, term) -> list of entries
    lookup = {}
    for r in records:
        key = (r['class'], r['subject'], r['term'])
        if key not in lookup:
            lookup[key] = []
        lookup[key].append(r)
    return lookup

def normalize(text):
    return re.sub(r'[^a-z0-9]', '', str(text).lower())

def verify_question_alignment(q, curriculum_lookup):
    """
    Verifies a single question against the curriculum lookup.
    Returns: (is_valid, error_msg, matched_curriculum_record)
    """
    cls = q.get('class')
    subj = q.get('subject')
    term = q.get('term', 'First Term')
    sw = q.get('source_week')
    topic = q.get('exact_source_topic', '')
    qid = q.get('id', 'UNKNOWN')

    key = (cls, subj, term)
    entries = curriculum_lookup.get(key)
    if not entries:
        return False, f"No curriculum entries for {cls} {subj} {term}", None

    # Parse week
    if isinstance(sw, str) and '-' in sw:
        try:
            parts = [int(p.strip()) for p in sw.split('-')]
            start_w, end_w = parts[0], parts[1]
        except Exception:
            return False, f"{qid}: invalid ranged week format '{sw}'", None
    else:
        try:
            start_w = end_w = int(sw)
        except Exception:
            return False, f"{qid}: invalid week format '{sw}'", None

    # Find matching curriculum record covering this week
    matched_entry = None
    for r in entries:
        r_start = r.get('week_start', r.get('week_number', 0))
        r_end = r.get('week_end', r.get('week_number', 0))
        if r_start <= start_w and r_end >= end_w:
            matched_entry = r
            break

    if not matched_entry:
        return False, f"{qid}: Week {sw} not found in First Term curriculum for {cls} {subj}", None

    # Check teachable content
    if not matched_entry.get('has_teachable_content', False):
        return False, f"{qid}: Week {sw} is NON-TEACHABLE ({matched_entry.get('main_topic')})", matched_entry

    # Check topic alignment
    norm_q = normalize(topic)
    norm_main = normalize(matched_entry.get('main_topic', ''))
    norm_subs = [normalize(s) for s in matched_entry.get('subtopics', [])]
    norm_orig = normalize(matched_entry.get('original_wording', ''))

    topic_matched = False
    if norm_q in norm_main or norm_main in norm_q:
        topic_matched = True
    elif any(norm_q in s or s in norm_q for s in norm_subs):
        topic_matched = True
    elif norm_q in norm_orig or norm_orig in norm_q:
        topic_matched = True
    else:
        # Check keyword overlap
        q_words = [w for w in re.split(r'[^a-z0-9]', topic.lower()) if len(w) > 3]
        target_text = (matched_entry.get('main_topic', '') + ' ' + 
                       ' '.join(matched_entry.get('subtopics', [])) + ' ' + 
                       matched_entry.get('original_wording', '')).lower()
        word_matches = sum(1 for w in q_words if w in target_text)
        if q_words and (word_matches / len(q_words)) >= 0.5:
            topic_matched = True

    if not topic_matched:
        return False, f"{qid}: topic mismatch: question has '{topic}', curriculum has '{matched_entry.get('main_topic')}'", matched_entry

    return True, None, matched_entry

def generate_full_alignment_table():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    curr_lookup = load_curriculum_lookup(os.path.join(base_dir, "data", "curriculum.json"))

    banks = [
        ("SS1", os.path.join(base_dir, "data", "question_bank_ss1.json")),
        ("SS2", os.path.join(base_dir, "data", "question_bank_ss2.json")),
        ("SS3", os.path.join(base_dir, "data", "question_bank_ss3.json"))
    ]

    alignment_records = []
    total_valid = 0
    total_invalid = 0

    for cls, path in banks:
        with open(path, "r", encoding="utf-8") as f:
            bank = json.load(f)

        for subj, questions in bank.items():
            for q in questions:
                valid, err, rec = verify_question_alignment(q, curr_lookup)
                if valid:
                    total_valid += 1
                    alignment_records.append({
                        "question_id": q["id"],
                        "class": cls,
                        "subject": subj,
                        "term": "First Term",
                        "source_week": q["source_week"],
                        "nerdc_curriculum_week": f"{rec['week_start']}-{rec['week_end']}" if rec['week_start'] != rec['week_end'] else str(rec['week_start']),
                        "nerdc_main_topic": rec["main_topic"].replace("\n", " "),
                        "question_assigned_topic": q["exact_source_topic"].replace("\n", " "),
                        "has_teachable_content": rec["has_teachable_content"],
                        "difficulty": q.get("difficulty", "easy"),
                        "alignment_status": "METADATA_ALIGNED"
                    })
                else:
                    total_invalid += 1
                    alignment_records.append({
                        "question_id": q["id"],
                        "class": cls,
                        "subject": subj,
                        "term": "First Term",
                        "source_week": q.get("source_week"),
                        "nerdc_curriculum_week": None,
                        "nerdc_main_topic": None,
                        "question_assigned_topic": q.get("exact_source_topic"),
                        "has_teachable_content": False,
                        "difficulty": q.get("difficulty"),
                        "alignment_status": f"MISALIGNED: {err}"
                    })

    # Save to data/curriculum_alignment_table.json
    out_json = os.path.join(base_dir, "data", "curriculum_alignment_table.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(alignment_records, f, indent=2, ensure_ascii=False)

    print(f"Curriculum alignment table generated: {len(alignment_records)} questions.")
    print(f"Verified aligned: {total_valid} | Misaligned: {total_invalid}")
    return total_valid, total_invalid

if __name__ == "__main__":
    generate_full_alignment_table()
