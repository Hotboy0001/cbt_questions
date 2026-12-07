"""
SS2 Question Bank & Weighted Sampling Automated Validation Test Suite (Python)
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
    json_path = os.path.join(base_dir, "data", "question_bank_ss2.json")
    
    if not os.path.exists(json_path):
        print(f"Error: {json_path} does not exist")
        sys.exit(1)

    with open(json_path, "r", encoding="utf-8") as f:
        bank = json.load(f)

    print("================================================================")
    print("SS2 QUESTION BANK PYTHON VALIDATION RUNNER")
    print("================================================================\n")

    subjects = list(bank.keys())
    print(f"Found {len(subjects)} subjects in SS2 question bank.\n")

    all_passed = True
    curr_lookup = load_curriculum_lookup()
    table_rows = []

    for subject_name in subjects:
        qs = bank[subject_name]
        errors = []
        warnings = []

        min_pool = 25 if subject_name == "Diction (Oral English)" else 30
        if len(qs) < min_pool:
            errors.append(f"Insufficient pool size: {len(qs)} < {min_pool}")

        ids = set()
        stems = set()
        opt_counts = Counter()
        diff_counts = Counter()
        week_counts = Counter()

        for idx, q in enumerate(qs):
            qid = q.get("id")
            if not qid or qid in ids:
                errors.append(f"Duplicate/missing ID: {qid}")
            ids.add(qid)

            if q.get("class") != "SS2":
                errors.append(f"{qid}: class must be SS2")
            if q.get("subject") != subject_name:
                errors.append(f"{qid}: subject mismatch")
            if q.get("term") != "First Term":
                errors.append(f"{qid}: term must be First Term")

            txt = q.get("question_text", "").strip()
            norm = "".join(c for c in txt.lower() if c.isalnum())
            if norm in stems:
                errors.append(f"{qid}: duplicate question stem")
            stems.add(norm)

            if "all of the above" in txt.lower() or "none of the above" in txt.lower():
                errors.append(f"{qid}: prohibited phrase in stem")

            opts = q.get("options", {})
            if set(opts.keys()) != {"A", "B", "C", "D"}:
                errors.append(f"{qid}: invalid option keys")
            else:
                vals = [str(v).strip() for v in opts.values()]
                if len(set(vals)) != 4:
                    errors.append(f"{qid}: duplicate option values")
                for v in vals:
                    if "all of the above" in v.lower() or "none of the above" in v.lower():
                        errors.append(f"{qid}: prohibited option text: {v}")

            c = q.get("correct_option")
            if c not in ["A", "B", "C", "D"]:
                errors.append(f"{qid}: invalid correct_option '{c}'")
            opt_counts[c] += 1

            d = q.get("difficulty")
            if d not in ["easy", "moderate", "challenging"]:
                errors.append(f"{qid}: invalid difficulty '{d}'")
            diff_counts[d] += 1

            week_counts[q.get("source_week")] += 1

            # Check curriculum alignment & teachable content
            c_valid, c_err, c_rec = verify_question_alignment(q, curr_lookup)
            if not c_valid:
                errors.append(f"Curriculum alignment error: {c_err}")

        # 100-seed simulation
        num_seeds = 100
        week_appearances = defaultdict(list)
        weeks_covered_list = []
        max_in_week_list = []
        w10_count = 0
        w11_count = 0
        w12_count = 0
        w13_count = 0
        first_seed_ids = None

        for s in range(1, num_seeds + 1):
            seed = f"SHIS/SS2/{s:03d}"
            selected = select_subject_questions(qs, seed, "SS2", "VALIDATION", subject_name)
            if len(selected) != 20:
                errors.append(f"Seed {seed}: selected {len(selected)} != 20")

            sel_weeks = Counter(q["source_week"] for q in selected)
            weeks_covered_list.append(len(sel_weeks))
            max_in_week = max(sel_weeks.values()) if sel_weeks else 0
            max_in_week_list.append(max_in_week)

            for w in week_counts:
                week_appearances[w].append(sel_weeks[w])

            if sel_weeks[10] or sel_weeks.get("10", 0):
                w10_count += 1
            if sel_weeks[11] or sel_weeks.get("11", 0):
                w11_count += 1
            if sel_weeks[12] or sel_weeks.get("12", 0):
                w12_count += 1
            if sel_weeks[13] or sel_weeks.get("13", 0):
                w13_count += 1

            if s == 1:
                first_seed_ids = [q["id"] for q in selected]

        # Reproducibility
        recheck = select_subject_questions(qs, "SHIS/SS2/001", "SS2", "VALIDATION", subject_name)
        if [q["id"] for q in recheck] != first_seed_ids:
            errors.append("Reproducibility failure: same seed gave different question selection")

        # Zero appearance check
        for w, apps in week_appearances.items():
            if sum(apps) == 0:
                errors.append(f"Teaching week {w} had 0 selections in 100 seeds")

        status = "PASS" if not errors and not warnings else ("WARN" if not errors else "FAIL")
        if errors:
            all_passed = False

        print(f"[{status}] {subject_name:32s} Pool: {len(qs)} | Opts: {dict(opt_counts)} | Diff: {dict(diff_counts)} | Min Wks: {min(weeks_covered_list)} | Max/Wk: {max(max_in_week_list)}")
        for e in errors:
            print(f"    ERROR: {e}")

    print("\n================================================================")
    print(f"OVERALL PYTHON RESULT: {'ALL 18 SUBJECTS PASSED' if all_passed else 'FAILURES DETECTED'}")
    print("================================================================\n")
    return all_passed

if __name__ == "__main__":
    success = validate_all()
    sys.exit(0 if success else 1)
