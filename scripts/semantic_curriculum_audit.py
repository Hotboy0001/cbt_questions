import json
import os
import re

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with",
    "by", "from", "up", "about", "into", "over", "after", "is", "are", "was", "were",
    "be", "been", "being", "have", "has", "had", "do", "does", "did", "which", "what",
    "when", "where", "who", "whom", "this", "that", "these", "those", "am", "it", "its",
    "as", "if", "each", "how", "all", "any", "both", "more", "most", "other", "some",
    "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very",
    "can", "will", "just", "should", "now", "following", "correct", "statement", "true",
    "best", "described", "refers", "defined", "known", "called", "example", "types",
    "one", "two", "three", "four", "term", "week", "class", "subject"
}

def extract_keywords(text):
    words = re.findall(r'[a-zA-Z]{3,}', text.lower())
    return {w for w in words if w not in STOPWORDS}

def run_semantic_audit():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    curr_path = os.path.join(base_dir, "data", "curriculum.json")
    with open(curr_path, "r", encoding="utf-8") as f:
        curriculum = json.load(f)

    # Build curriculum lookup
    curr_lookup = {}
    for entry in curriculum:
        if entry.get("term") == "First Term":
            key = (entry["class"], entry["subject"])
            if key not in curr_lookup:
                curr_lookup[key] = []
            curr_lookup[key].append(entry)

    banks = [
        ("SS1", os.path.join(base_dir, "data", "question_bank_ss1.json")),
        ("SS2", os.path.join(base_dir, "data", "question_bank_ss2.json")),
        ("SS3", os.path.join(base_dir, "data", "question_bank_ss3.json"))
    ]

    total_questions = 0
    high_confidence = 0
    flagged_for_review = []
    audit_records = []

    for cls, path in banks:
        with open(path, "r", encoding="utf-8") as f:
            bank = json.load(f)

        for subj, questions in bank.items():
            entries = curr_lookup.get((cls, subj), [])
            for q in questions:
                total_questions += 1
                qid = q["id"]
                sw = q["source_week"]
                
                # Match week entry
                matched = None
                for e in entries:
                    w_start = e.get("week_start", e.get("week_number", 0))
                    w_end = e.get("week_end", e.get("week_number", 0))
                    if isinstance(sw, int) and w_start <= sw <= w_end:
                        matched = e
                        break
                    elif isinstance(sw, str) and '-' in sw:
                        try:
                            s, end = [int(x) for x in sw.split('-')]
                            if w_start <= s and w_end >= end:
                                matched = e
                                break
                        except:
                            pass

                curr_text = ""
                if matched:
                    curr_text = f"{matched.get('main_topic', '')} {' '.join(matched.get('subtopics', []))} {matched.get('original_wording', '')}"
                
                curr_kw = extract_keywords(curr_text)
                topic_kw = extract_keywords(q.get("exact_source_topic", ""))
                all_topic_kw = curr_kw | topic_kw

                q_stem_kw = extract_keywords(q["question_text"])
                correct_opt_text = q["options"].get(q["correct_option"], "")
                ans_kw = extract_keywords(correct_opt_text)
                expl_kw = extract_keywords(q.get("short_teacher_explanation", ""))
                q_content_kw = q_stem_kw | ans_kw | expl_kw

                overlap = all_topic_kw & q_content_kw
                overlap_count = len(overlap)

                # Determine lexical screening status
                if overlap_count >= 1:
                    status = "LEXICALLY_CORROBORATED"
                    high_confidence += 1
                else:
                    # In subjects like mathematics, question is a numeric formulation with symbols
                    if subj in ["General Mathematics", "Further Mathematics"] and re.search(r'[0-9=+\-*/^xX]', q["question_text"]):
                        status = "NUMERIC_TOPIC_HEURISTIC"
                        high_confidence += 1
                    else:
                        status = "REQUIRES_PEDAGOGICAL_REVIEW"
                        flagged_for_review.append({
                            "question_id": qid,
                            "class": cls,
                            "subject": subj,
                            "source_week": sw,
                            "assigned_topic": q["exact_source_topic"],
                            "question_text": q["question_text"],
                            "correct_answer": correct_opt_text,
                            "reason": "Lexical keyword overlap heuristic did not find common tokens with curriculum title; requires manual pedagogical review",
                            "overlap_words": list(overlap)
                        })

                audit_records.append({
                    "question_id": qid,
                    "class": cls,
                    "subject": subj,
                    "source_week": sw,
                    "assigned_topic": q["exact_source_topic"],
                    "screening_status": status,
                    "keyword_overlap": list(overlap)
                })

    report = {
        "total_questions_audited": total_questions,
        "lexically_corroborated_or_numeric": high_confidence,
        "requires_pedagogical_review_count": len(flagged_for_review),
        "flagged_items": flagged_for_review,
        "all_records": audit_records
    }

    report_path = os.path.join(base_dir, "data", "semantic_curriculum_audit.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("=== LEXICAL CURRICULUM SCREENING AUDIT COMPLETE ===")
    print(f"Total questions audited: {total_questions}")
    print(f"Lexically corroborated / numeric formulation: {high_confidence} ({round(high_confidence/total_questions*100, 1)}%)")
    print(f"Requires pedagogical review: {len(flagged_for_review)}")
    if flagged_for_review:
        print("\nSample items flagged for manual review:")
        for item in flagged_for_review[:10]:
            print(f"  [{item['question_id']} ({item['class']} - {item['subject']} Wk {item['source_week']})] Topic: {item['assigned_topic']}")
            print(f"      Q: {item['question_text'][:70]}...")
            print(f"      Ans: {item['correct_answer'][:50]}")
    return report

if __name__ == "__main__":
    run_semantic_audit()
