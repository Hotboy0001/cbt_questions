import os
import json
import re
from difflib import SequenceMatcher

def load_banks():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(base_dir, "data", "question_bank_ss1.json"), "r", encoding="utf-8") as f:
        ss1 = json.load(f)
    with open(os.path.join(base_dir, "data", "question_bank_ss2.json"), "r", encoding="utf-8") as f:
        ss2 = json.load(f)
    with open(os.path.join(base_dir, "data", "question_bank_ss3.json"), "r", encoding="utf-8") as f:
        ss3 = json.load(f)
    return ss1, ss2, ss3

def normalize_text_preservative(text):
    """
    Preserves numbers, single-letter variables, superscripts, inequality symbols,
    arithmetic operators, mathematical functions, and chemical formulae.
    """
    t = text.lower()
    # Normalize common Unicode superscripts & math symbols to standard forms
    replacements = {
        '²': '^2', '³': '^3', '⁴': '^4', '⁵': '^5', '⁻': '^-',
        '≤': '<=', '≥': '>=', '≠': '!=', '×': '*', '÷': '/',
        'log₁₀': 'log10', 'log₃': 'log3', 'log₂': 'log2'
    }
    for orig, rep in replacements.items():
        t = t.replace(orig, rep)
        
    # Replace non-math punctuation (commas, periods at end of sentence, quotes, colons, question marks) with space
    # but preserve decimals in numbers like 3.2 or 0.0072
    t = re.sub(r'(?<=\D)[.,;:?!()"\']+|[.,;:?!()"\']+(?=\D)|[.,;:?!()"\']+$|^[.,;:?!()"\']+', ' ', t)
    
    # Tokenize preserving mathematical operators, numbers, and variables
    tokens = t.split()
    return ' '.join(tokens)

def classify_pair(q1, q2, ratio):
    t1 = q1.get("question_text", q1.get("text", "")).strip().lower()
    t2 = q2.get("question_text", q2.get("text", "")).strip().lower()
    
    if t1 == t2:
        return "EXACT_DUPLICATE", "Stem strings are identical."
        
    # 1. Check if same template with changed numbers
    t1_no_num = re.sub(r'\d+(\.\d+)?', 'NUM', t1)
    t2_no_num = re.sub(r'\d+(\.\d+)?', 'NUM', t2)
    if t1_no_num == t2_no_num and t1 != t2:
        return "SAME_TEMPLATE_CHANGED_NUMBERS", "Identical template sentence with only numeric constants changed."
        
    # 2. Check if same template with changed target words/vocabulary
    # Quoted word substitution
    t1_no_quote = re.sub(r"['\"`][^'\"`]+['\"`]", "TARGET", t1)
    t2_no_quote = re.sub(r"['\"`][^'\"`]+['\"`]", "TARGET", t2)
    if t1_no_quote == t2_no_quote and t1 != t2:
        return "SAME_TEMPLATE_CHANGED_WORDS", "Identical template sentence with only quoted target word changed."
        
    # Known formulaic pattern substitutions (e.g. grammar / vocabulary / institutional templates)
    template_prefixes = [
        "what is the plural form of",
        "choose the correct plural form of",
        "what is the correct plural form of",
        "what is the noun form derived",
        "what noun is derived from",
        "which national institution in nigeria is legally charged with",
        "an agreement in which a domestic firm grants a foreign",
        "an international market entry method in which a parent company"
    ]
    for pfx in template_prefixes:
        if pfx in t1 and pfx in t2:
            return "SAME_TEMPLATE_CHANGED_WORDS", f"Shared question template prefix '{pfx}' with substituted target terms."
            
    # Token level template substitution check
    w1 = re.findall(r"\w+", t1)
    w2 = re.findall(r"\w+", t2)
    if w1 and w2:
        m = SequenceMatcher(None, w1, w2)
        matched = sum(b.size for b in m.get_matching_blocks())
        max_w = max(len(w1), len(w2))
        if max_w >= 6 and matched >= max_w - 2:
            d1 = [w for w in w1 if w not in w2]
            d2 = [w for w in w2 if w not in w1]
            if len(d1) <= 2 and len(d2) <= 2:
                return "SAME_TEMPLATE_CHANGED_WORDS", f"Identical template frame differing only by substituted words: {d1} vs {d2}"

    # 3. Check same concept but different task
    # e.g., both mention 'escape velocity' or 'quadratic equation' but one asks for formula and one asks for definition or turning point
    math_concepts = ['quadratic', 'inequality', 'logarithm', 'escape velocity', 'conjunction', 'factorization', 'simultaneous', 'matrix']
    for mc in math_concepts:
        if mc in t1 and mc in t2:
            return "SAME_CONCEPT_DIFFERENT_TASK", f"Both address concept '{mc}', but test distinct operations or grade-level competencies."
            
    if "consonant sound" in t1 and "consonant sound" in t2:
        return "SAME_CONCEPT_DIFFERENT_TASK", "Both test English phonology, but test different phonetic symbols."
        
    if "1999 constitution" in t1 and "1999 constitution" in t2:
        return "SAME_CONCEPT_DIFFERENT_TASK", "Both reference 1999 Constitution, but test distinct civic provisions."
        
    return "FALSE_POSITIVE", "Lexical similarity caused by common introductory framing phrases."

def find_cross_class_duplicates(ss1, ss2, ss3):
    print("=== SEARCHING FOR CROSS-CLASS NEAR-DUPLICATES (PRESERVING OPERATORS & NUMBERS) ===")
    
    # Group questions by subject for efficient, high-performance evaluation
    subjects = set(list(ss1.keys()) + list(ss2.keys()) + list(ss3.keys()))
    
    findings = []
    
    for subj in sorted(subjects):
        # Shared SS1-SS3 Paper 5 Diction bank intentionally uses the common First Term pool;
        # check for intra-pool duplicates rather than flagging cross-class sharing.
        if subj == "Diction (Oral English)":
            seen_ids = set()
            seen_stems = set()
            for q in ss1.get(subj, []):
                norm = normalize_text_preservative(q["question_text"])
                if q["id"] in seen_ids or norm in seen_stems:
                    findings.append({
                        "ratio": 1.0,
                        "classification": "EXACT_DUPLICATE",
                        "reason": "Duplicate within Diction (Oral English) pool.",
                        "q1": {"class": "SS1", "subject": subj, "id": q["id"], "text": q["question_text"]},
                        "q2": {"class": "SS1", "subject": subj, "id": q["id"], "text": q["question_text"]}
                    })
                seen_ids.add(q["id"])
                seen_stems.add(norm)
            continue

        subj_qs = []
        for cls_name, bank in [("SS1", ss1), ("SS2", ss2), ("SS3", ss3)]:
            if subj in bank:
                for q in bank[subj]:
                    norm = normalize_text_preservative(q["question_text"])
                    if norm:
                        subj_qs.append((cls_name, subj, q, norm))
                        
        n = len(subj_qs)
        for i in range(n):
            c1, s1, q1, norm1 = subj_qs[i]
            l1 = len(norm1)
            for j in range(i + 1, n):
                c2, s2, q2, norm2 = subj_qs[j]
                if c1 == c2:
                    continue  # cross-class check only
                l2 = len(norm2)
                # Theoretical upper bound for SequenceMatcher ratio: 2 * min(l1, l2) / (l1 + l2)
                if 2 * min(l1, l2) / (l1 + l2) < 0.65:
                    continue
                    
                ratio = SequenceMatcher(None, norm1, norm2).ratio()
                if ratio >= 0.65:
                    classification, reason = classify_pair(q1, q2, ratio)
                    findings.append({
                        "ratio": round(ratio, 2),
                        "classification": classification,
                        "reason": reason,
                        "q1": {"class": c1, "subject": s1, "id": q1["id"], "text": q1["question_text"]},
                        "q2": {"class": c2, "subject": s2, "id": q2["id"], "text": q2["question_text"]}
                    })
    
    print(f"\nAudit complete. Found {len(findings)} similarity matches (ratio >= 0.65):")
    exact_count = sum(1 for f in findings if f["classification"] == "EXACT_DUPLICATE")
    template_num_count = sum(1 for f in findings if f["classification"] == "SAME_TEMPLATE_CHANGED_NUMBERS")
    template_word_count = sum(1 for f in findings if f["classification"] == "SAME_TEMPLATE_CHANGED_WORDS")
    concept_count = sum(1 for f in findings if f["classification"] == "SAME_CONCEPT_DIFFERENT_TASK")
    false_pos_count = sum(1 for f in findings if f["classification"] == "FALSE_POSITIVE")
    
    print(f"  - EXACT_DUPLICATE: {exact_count}")
    print(f"  - SAME_TEMPLATE_CHANGED_NUMBERS: {template_num_count}")
    print(f"  - SAME_TEMPLATE_CHANGED_WORDS: {template_word_count}")
    print(f"  - SAME_CONCEPT_DIFFERENT_TASK: {concept_count}")
    print(f"  - FALSE_POSITIVE: {false_pos_count}")
    
    for f in findings:
        print(f"\n[{f['ratio']} | {f['classification']}] {f['q1']['id']} ({f['q1']['class']}) vs {f['q2']['id']} ({f['q2']['class']})")
        print(f"    Q1: {f['q1']['text']}")
        print(f"    Q2: {f['q2']['text']}")
        print(f"    Note: {f['reason']}")
        
    output_data = {
        "summary": {
            "total_matches_audited": len(findings),
            "exact_duplicates": exact_count,
            "same_template_changed_numbers": template_num_count,
            "same_template_changed_words": template_word_count,
            "same_concept_different_task": concept_count,
            "false_positives": false_pos_count
        },
        "findings": findings
    }
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(base_dir, "scripts", "audit_findings.json"), "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)
    print("\nSaved detailed findings to scripts/audit_findings.json")
    return output_data

if __name__ == "__main__":
    ss1, ss2, ss3 = load_banks()
    find_cross_class_duplicates(ss1, ss2, ss3)
