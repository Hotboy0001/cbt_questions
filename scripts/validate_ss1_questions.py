"""
SS1 Question Bank & Weighted Sampling Automated Validation Test Suite (Python)
Standard Height International School - Offline CBT System
"""
import json
import math
import hashlib
import os
import sys
from collections import Counter, defaultdict

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from curriculum_aligner import load_curriculum_lookup, verify_question_alignment

def get_week_num(w):
    if isinstance(w, int):
        return float(w)
    if isinstance(w, str):
        if "-" in w:
            return float(w.split("-")[0])
        try:
            return float(w)
        except:
            return 1.0
    return 1.0

def hash_seed_to_float(seed_str):
    h = hashlib.md5(seed_str.encode("utf-8")).hexdigest()
    return int(h[:8], 16) / 4294967296.0

class Mulberry32:
    def __init__(self, seed_str):
        h = 0
        for ch in seed_str:
            h = ((h << 5) - h + ord(ch)) & 0xFFFFFFFF
        self.s = h if h != 0 else 1337

    def next_float(self):
        self.s = (self.s + 0x6D2B79F5) & 0xFFFFFFFF
        t = self.s ^ (self.s >> 15)
        t = (t * (1 | self.s)) & 0xFFFFFFFF
        t = (t + ((t ^ (t >> 7)) * (61 | t))) & 0xFFFFFFFF
        return (((t ^ (t >> 14)) & 0xFFFFFFFF) >> 0) / 4294967296.0

def select_subject_questions(questions, reg_number, student_class, paper_group, subject):
    unique_weeks = sorted(list(set(get_week_num(q["source_week"]) for q in questions)))
    n = len(unique_weeks)
    week_weights = {}
    for idx, w in enumerate(unique_weeks):
        linear_w = (1.15 - 0.30 * (idx / (n - 1))) if n > 1 else 1.0
        week_weights[w] = math.pow(linear_w, 2.5)

    pool = []
    for q in questions:
        w_val = get_week_num(q["source_week"])
        base_weight = week_weights.get(w_val, 1.0)
        q_seed = f"{reg_number}_{student_class}_{paper_group}_{subject}_{q['id']}"
        rnd_var = hash_seed_to_float(q_seed)
        final_weight = base_weight * (0.95 + rnd_var * 0.10)
        pool.append({
            "question": q,
            "weight": final_weight,
            "week": q["source_week"]
        })

    prng = Mulberry32(f"SAMPLE_{reg_number}_{student_class}_{paper_group}_{subject}")
    selected = []
    week_counts = Counter()
    available = list(pool)
    target_count = 20

    while len(selected) < target_count and available:
        candidates = [item for item in available if week_counts[item["week"]] < 4]
        if len(selected) + len(candidates) < target_count:
            candidates = list(available)

        total_w = sum(item["weight"] for item in candidates)
        if total_w <= 0:
            break

        r = prng.next_float() * total_w
        acc = 0.0
        chosen_idx = -1
        for idx, item in enumerate(candidates):
            acc += item["weight"]
            if acc >= r or idx == len(candidates) - 1:
                chosen_idx = idx
                break

        chosen = candidates[chosen_idx]
        selected.append(chosen["question"])
        week_counts[chosen["week"]] += 1
        available = [item for item in available if item["question"]["id"] != chosen["question"]["id"]]

    return selected

def validate_all():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(base_dir, "data", "question_bank_ss1.json")
    
    if not os.path.exists(json_path):
        print(f"Error: {json_path} does not exist")
        sys.exit(1)

    with open(json_path, "r", encoding="utf-8") as f:
        bank = json.load(f)

    print("================================================================")
    print("SS1 QUESTION BANK PYTHON VALIDATION RUNNER")
    print("================================================================\n")

    all_passed = True
    curr_lookup = load_curriculum_lookup()
    num_seeds = 100
    seeds = [f"SHIS/SS1/{i:03d}" for i in range(1, num_seeds + 1)]

    for subject, questions in bank.items():
        errors = []
        warnings = []

        min_pool = 25 if subject == "Diction (Oral English)" else 30
        if len(questions) < min_pool:
            errors.append(f"Bank size {len(questions)} < {min_pool}")

        ids = set()
        stems = set()
        correct_opts = []
        diffs = []
        weeks = set()

        for q in questions:
            qid = q.get("id")
            if not qid or qid in ids:
                errors.append(f"Invalid or duplicate ID: {qid}")
            ids.add(qid)

            if q.get("class") != "SS1": errors.append(f"{qid}: class not SS1")
            if q.get("subject") != subject: errors.append(f"{qid}: subject mismatch")
            if q.get("term") != "First Term": errors.append(f"{qid}: term not First Term")

            txt = q.get("question_text", "").strip()
            norm_stem = "".join(c.lower() for c in txt if c.isalnum() or c.isspace()).strip()
            if norm_stem in stems:
                errors.append(f"{qid}: duplicate stem")
            stems.add(norm_stem)

            if "all of the above" in txt.lower() or "none of the above" in txt.lower():
                errors.append(f"{qid}: prohibited phrase in question text")

            opts = q.get("options", {})
            if set(opts.keys()) != {"A", "B", "C", "D"}:
                errors.append(f"{qid}: options keys must be A, B, C, D")
            elif len(set(opts.values())) != 4:
                errors.append(f"{qid}: duplicate option values")

            for v in opts.values():
                if "all of the above" in str(v).lower() or "none of the above" in str(v).lower():
                    errors.append(f"{qid}: prohibited phrase in option text: {v}")

            c = q.get("correct_option")
            if c not in ["A", "B", "C", "D"]:
                errors.append(f"{qid}: invalid correct option: {c}")
            correct_opts.append(c)

            d = q.get("difficulty")
            if d not in ["easy", "moderate", "challenging"]:
                errors.append(f"{qid}: invalid difficulty: {d}")
            diffs.append(d)

            w = q.get("source_week")
            weeks.add(w)

            # Check curriculum alignment & teachable content
            c_valid, c_err, c_rec = verify_question_alignment(q, curr_lookup)
            if not c_valid:
                errors.append(f"Curriculum alignment error: {c_err}")

        # Simulation
        weeks_covered = []
        max_per_week = []
        first_attempt = None

        for idx, seed in enumerate(seeds):
            sel = select_subject_questions(questions, seed, "SS1", "VAL_GROUP", subject)
            if len(sel) != 20:
                errors.append(f"{seed}: selected {len(sel)} != 20")

            w_counts = Counter(item["source_week"] for item in sel)
            weeks_covered.append(len(w_counts))
            max_per_week.append(max(w_counts.values()))

            if idx == 0:
                first_attempt = [item["id"] for item in sel]

        # Reproducibility check
        recheck = select_subject_questions(questions, seeds[0], "SS1", "VAL_GROUP", subject)
        if [item["id"] for item in recheck] != first_attempt:
            errors.append("Reproducibility check failed")

        min_wks = min(weeks_covered)
        max_in_w = max(max_per_week)
        opt_counts = dict(Counter(correct_opts))
        diff_counts = dict(Counter(diffs))

        status = "PASS" if not errors and not warnings else ("WARN" if not errors else "FAIL")
        if errors:
            all_passed = False

        print(f"[{status}] {subject:35s}: Bank={len(questions)} | Opts={opt_counts} | MinWks={min_wks} | Max/Wk={max_in_w}")
        for e in errors:
            print(f"    ERROR: {e}")

    print("\n================================================================")
    print(f"PYTHON VALIDATION STATUS: {'ALL CHECKS PASSED' if all_passed else 'FAILURES DETECTED'}")
    print("================================================================\n")

    return all_passed

if __name__ == "__main__":
    passed = validate_all()
    sys.exit(0 if passed else 1)
