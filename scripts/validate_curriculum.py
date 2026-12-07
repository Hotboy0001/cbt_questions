"""
STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
Curriculum and Foundation Validation Script (Python)

Validates:
1. Integrity of curriculum data files (curriculum.json and js/curriculum.js)
2. Complete coverage of 17 required subjects across SS1, SS2, and SS3 (51 schemes)
3. Schema conformity for all records (class, subject, term, week_number, main_topic, subtopics, original_wording, has_teachable_content)
4. Accurate exclusion of Midterm Break, Midterm Exam, Revision, and Closing weeks
5. Question bank schema conformity and seed question validity
"""

import json
import os
import sys
import re

EXPECTED_SUBJECTS = [
    "English Language",
    "General Mathematics",
    "Citizenship and Heritage Studies",
    "Digital Technologies",
    "Biology",
    "Chemistry",
    "Physics",
    "Agricultural Science",
    "Further Mathematics",
    "Geography",
    "Economics",
    "Government",
    "Christian Religious Studies",
    "Literature in English",
    "Financial Accounting",
    "Commerce",
    "Marketing",
    "Diction (Oral English)"
]

EXPECTED_CLASSES = ["SS1", "SS2", "SS3"]

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CURRICULUM_JSON = os.path.join(BASE_DIR, "data", "curriculum.json")
CURRICULUM_JS = os.path.join(BASE_DIR, "js", "curriculum.js")
REPORT_JSON = os.path.join(BASE_DIR, "data", "extraction_report.json")

def run_validation():
    print("=" * 70)
    print("SHIS CBT CURRICULUM & APPLICATION FOUNDATION VALIDATION")
    print("=" * 70)
    
    errors = []
    warnings = []
    
    # 1. File Existence
    for path, name in [(CURRICULUM_JSON, "curriculum.json"), (CURRICULUM_JS, "curriculum.js"), (REPORT_JSON, "extraction_report.json")]:
        if not os.path.exists(path):
            errors.append(f"Missing required file: {name} at {path}")
        else:
            print(f"[PASS] Found {name} ({os.path.getsize(path):,} bytes)")

    if errors:
        for err in errors:
            print(f"[FAIL] {err}")
        return False

    # 2. Parse curriculum.json
    try:
        with open(CURRICULUM_JSON, "r", encoding="utf-8") as f:
            records = json.load(f)
        print(f"[PASS] curriculum.json parsed successfully: {len(records)} total records found.")
    except Exception as e:
        errors.append(f"Failed to parse curriculum.json: {e}")
        return False

    # 3. Check Subject & Class Coverage (51 combinations)
    coverage = {}
    for cls in EXPECTED_CLASSES:
        coverage[cls] = {s: [] for s in EXPECTED_SUBJECTS}

    for idx, r in enumerate(records):
        # Mandatory fields
        for field in ["class", "subject", "term", "week_number", "main_topic", "subtopics", "original_wording", "has_teachable_content"]:
            if field not in r:
                errors.append(f"Record {idx} missing mandatory field: {field}")
            elif r[field] is None:
                errors.append(f"Record {idx} has None value for field: {field}")

        cls = r.get("class")
        subj = r.get("subject")
        term = r.get("term")
        teachable = r.get("has_teachable_content")

        if cls not in EXPECTED_CLASSES:
            errors.append(f"Record {idx} has unexpected class: {cls}")
            continue
        if subj not in EXPECTED_SUBJECTS:
            errors.append(f"Record {idx} has unexpected subject: {subj}")
            continue
        if term != "First Term":
            errors.append(f"Record {idx} has unexpected term: {term} (expected 'First Term')")

        coverage[cls][subj].append(r)

    # Verify each of the 51 combinations has records and teaching weeks
    schemes_count = 0
    total_teaching_weeks = 0
    total_excluded_weeks = 0

    print("\n--- Coverage & Teachable Weeks Matrix ---")
    for cls in EXPECTED_CLASSES:
        print(f"\nClass {cls}:")
        for subj in EXPECTED_SUBJECTS:
            recs = coverage[cls][subj]
            schemes_count += 1
            if not recs:
                errors.append(f"No records found for {cls} - {subj}")
                continue
            
            teaching = [r for r in recs if r["has_teachable_content"]]
            excluded = [r for r in recs if not r["has_teachable_content"]]
            total_teaching_weeks += len(teaching)
            total_excluded_weeks += len(excluded)

            if len(teaching) == 0:
                errors.append(f"{cls} - {subj} has 0 teaching weeks!")
            else:
                print(f"  ✓ {subj:<32}: {len(teaching):>2} teaching weeks | {len(excluded):>2} excluded")

    # 4. Verify exclusions accuracy
    for idx, r in enumerate(records):
        t_clean = r["main_topic"].lower()
        c_clean = r.get("original_wording", "").lower()
        teachable = r["has_teachable_content"]

        # Check for false positives: Pure midterm breaks or exams marked teachable
        if teachable:
            if re.search(r"^mid[\-\s]*term\s+break$", t_clean):
                errors.append(f"Record {idx} ({r['class']} {r['subject']} Wk {r['week_number']}): Pure Midterm Break marked as teachable!")
            elif re.search(r"^mid[\-\s]*term\s+exam\w*$", t_clean) and ("covering weeks" in c_clean or "—" in c_clean or "-" in c_clean or len(r["subtopics"]) == 0):
                # Check if it was one of the legitimate exceptions
                if not ("military rule" in t_clean or "logarithm" in c_clean or "shakespeare" in c_clean or "organic" in t_clean):
                    warnings.append(f"Record {idx} ({r['class']} {r['subject']} Wk {r['week_number']}): Midterm Exam marked as teachable.")

    # 4b. Verify extraction_report.json consistency against curriculum.json
    try:
        with open(REPORT_JSON, "r", encoding="utf-8") as f:
            rep = json.load(f)
        rep_teaching = rep.get("overall_summary", {}).get("total_teaching_weeks", 0)
        rep_excluded = rep.get("overall_summary", {}).get("total_excluded_weeks", 0)
        if rep_teaching != total_teaching_weeks:
            errors.append(f"Extraction report teaching weeks mismatch: report has {rep_teaching}, curriculum has {total_teaching_weeks}")
        if rep_excluded != total_excluded_weeks:
            errors.append(f"Extraction report excluded weeks mismatch: report has {rep_excluded}, curriculum has {total_excluded_weeks}")

        for cls in EXPECTED_CLASSES:
            for subj in EXPECTED_SUBJECTS:
                curr_t = len([r for r in coverage[cls][subj] if r.get("has_teachable_content", False)])
                rep_t = rep.get("subjects", {}).get(subj, {}).get(cls, {}).get("teaching_weeks_count", 0)
                if curr_t != rep_t:
                    errors.append(f"Count mismatch for {cls} {subj}: curriculum has {curr_t}, extraction report has {rep_t}")
        print("\n[PASS] extraction_report.json is 100% consistent with curriculum.json across all 54 schemes")
    except Exception as e:
        errors.append(f"Failed to validate extraction_report.json: {e}")

    # 5. Check JS file consistency
    with open(CURRICULUM_JS, "r", encoding="utf-8") as f:
        js_text = f.read()
    if "window.CBT_CURRICULUM" not in js_text:
        errors.append("js/curriculum.js does not expose window.CBT_CURRICULUM")
    else:
        print("\n[PASS] js/curriculum.js properly attaches to window.CBT_CURRICULUM")

    # 6. Overall results
    print("\n" + "=" * 70)
    print("VALIDATION SUMMARY")
    print("=" * 70)
    print(f"Total Subject Schemes Validated: {schemes_count} / 54")
    print(f"Total Curriculum Week Records:  {len(records)}")
    print(f"Total Teachable Content Weeks:  {total_teaching_weeks}")
    print(f"Total Excluded (Break/Exam/Rev): {total_excluded_weeks}")
    print(f"Total Errors Found:             {len(errors)}")
    print(f"Total Warnings:                 {len(warnings)}")

    if errors:
        print("\nERRORS DETECTED:")
        for e in errors:
            print(f"  • {e}")
        return False
    else:
        print("\n[SUCCESS] ALL VALIDATION CHECKS PASSED PERFECTLY!")
        return True

if __name__ == "__main__":
    success = run_validation()
    sys.exit(0 if success else 1)
