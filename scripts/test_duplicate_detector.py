import json
import re
from difflib import SequenceMatcher

def check_template_changed_words(t1, t2):
    t1_clean = t1.strip().lower()
    t2_clean = t2.strip().lower()

    if t1_clean == t2_clean:
        return False, ""

    # 1. Strip quotes content
    q1_sub = re.sub(r"['\"`][^'\"`]+['\"`]", "TARGET", t1_clean)
    q2_sub = re.sub(r"['\"`][^'\"`]+['\"`]", "TARGET", t2_clean)
    if q1_sub == q2_sub:
        return True, "Identical template with changed quoted target word"

    # 2. Token-level diff
    w1 = re.findall(r"\w+", t1_clean)
    w2 = re.findall(r"\w+", t2_clean)
    if not w1 or not w2:
        return False, ""

    matcher = SequenceMatcher(None, w1, w2)
    matching_blocks = matcher.get_matching_blocks()
    total_matched = sum(b.size for b in matching_blocks)
    max_len = max(len(w1), len(w2))

    # If > 80% words are identical and the difference is 1 or 2 substituted words in an otherwise identical frame
    if max_len >= 6 and total_matched >= max_len - 2:
        diff1 = [w for w in w1 if w not in w2]
        diff2 = [w for w in w2 if w not in w1]
        if len(diff1) <= 2 and len(diff2) <= 2:
            return True, f"Identical template frame with substituted target words: {diff1} vs {diff2}"

    return False, ""

if __name__ == "__main__":
    t_pairs = [
        ("What is the plural form of the irregular noun 'criterion'?", "What is the plural form of the irregular noun 'crisis'?"),
        ("Choose the correct plural form of the compound noun 'passer-by':", "What is the correct plural form of the compound noun 'mother-in-law'?"),
        ("What is the noun form derived by nominalizing the adjective 'brave'?", "What noun is derived from the adjective 'accurate'?"),
        ("What is the noun form derived from the adjective 'scarce'?", "What noun is derived from the adjective 'accurate'?")
    ]
    for p1, p2 in t_pairs:
        res, reason = check_template_changed_words(p1, p2)
        print(f"P1: {p1}\nP2: {p2}\nResult: {res} ({reason})\n")
