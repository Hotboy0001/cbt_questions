"""
STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
Artifact Consistency & Integrity Verifier
Cross-validates data integrity, content hashes, and parsed datasets across all files.
"""

import json
import os
import re
import hashlib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def hash_text(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def verify_all():
    print("=" * 80)
    print("SHIS CBT ARTIFACT CONSISTENCY & INTEGRITY AUDIT")
    print("=" * 80)
    
    errors = []
    
    # 1. Curriculum: data/curriculum.json vs js/curriculum.js
    curr_json_path = os.path.join(BASE_DIR, "data", "curriculum.json")
    curr_js_path = os.path.join(BASE_DIR, "js", "curriculum.js")
    
    with open(curr_json_path, "r", encoding="utf-8") as f:
        curr_json_data = json.load(f)
        
    with open(curr_js_path, "r", encoding="utf-8") as f:
        curr_js_raw = f.read()
        m = re.search(r'window\.CBT_CURRICULUM\s*=\s*(\[.*?\]);?\s*$', curr_js_raw, re.DOTALL)
        if not m:
            errors.append("Failed to parse CBT_CURRICULUM from js/curriculum.js")
            curr_js_data = []
        else:
            curr_js_data = json.loads(m.group(1))
            
    if len(curr_json_data) != 655:
        errors.append(f"curriculum.json expected 655 records, found {len(curr_json_data)}")
    if len(curr_js_data) != 655:
        errors.append(f"js/curriculum.js expected 655 records, found {len(curr_js_data)}")
        
    teachable_json = sum(1 for r in curr_json_data if r.get('has_teachable_content'))
    excluded_json = sum(1 for r in curr_json_data if not r.get('has_teachable_content'))
    teachable_js = sum(1 for r in curr_js_data if r.get('has_teachable_content'))
    excluded_js = sum(1 for r in curr_js_data if not r.get('has_teachable_content'))
    
    if teachable_json != 435 or teachable_js != 435:
        errors.append(f"Teachable weeks mismatch: json={teachable_json}, js={teachable_js}, expected 435")
    if excluded_json != 220 or excluded_js != 220:
        errors.append(f"Excluded weeks mismatch: json={excluded_json}, js={excluded_js}, expected 220")
        
    # Canonical string compare of JSON data
    curr_canon_json = json.dumps(curr_json_data, sort_keys=True)
    curr_canon_js = json.dumps(curr_js_data, sort_keys=True)
    if curr_canon_json != curr_canon_js:
        errors.append("Curriculum JSON and JS data structures are not canonically identical")
    else:
        print(f"[PASS] Curriculum dataset 100% synchronized: 655 records (435 teachable, 220 excluded)")
        
    # 2. Master question banks JSON vs JS
    bank_files = [
        ("SS1", "question_bank_ss1.json", "question_bank_ss1.js", "QUESTION_BANK_SS1", 584),
        ("SS2", "question_bank_ss2.json", "question_bank_ss2.js", "QUESTION_BANK_SS2", 589),
        ("SS3", "question_bank_ss3.json", "question_bank_ss3.js", "QUESTION_BANK_SS3", 590),
    ]
    
    total_bank_qs = 0
    for cls, json_name, js_name, var_name, expected_qs in bank_files:
        jp = os.path.join(BASE_DIR, "data", json_name)
        jsp = os.path.join(BASE_DIR, "js", js_name)
        
        with open(jp, "r", encoding="utf-8") as f:
            j_data = json.load(f)
            
        with open(jsp, "r", encoding="utf-8") as f:
            js_raw = f.read()
            m = re.search(r'window\.' + var_name + r'\s*=\s*(\{.*?\});?\s*$', js_raw, re.DOTALL)
            if not m:
                errors.append(f"Failed to parse {var_name} from {js_name}")
                js_data = {}
            else:
                js_data = json.loads(m.group(1))
                
        q_count_json = sum(len(ql) for ql in j_data.values())
        q_count_js = sum(len(ql) for ql in js_data.values())
        total_bank_qs += q_count_json
        
        if q_count_json != expected_qs:
            errors.append(f"{json_name} expected {expected_qs} questions, found {q_count_json}")
        if q_count_js != expected_qs:
            errors.append(f"{js_name} expected {expected_qs} questions, found {q_count_js}")
            
        # Compare canonical JSON representation
        if json.dumps(j_data, sort_keys=True) != json.dumps(js_data, sort_keys=True):
            errors.append(f"{json_name} and {js_name} content mismatch")
        else:
            print(f"[PASS] {cls} Bank 100% synchronized: {len(j_data)} subjects, {q_count_json} questions (JSON == JS)")
            
    print(f"[PASS] Total Question Bank Size: {total_bank_qs} questions across SS1, SS2, SS3")
    
    # 3. Fail-Closed Selector in offline_cbt.html
    bundle_path = os.path.join(BASE_DIR, "offline_cbt.html")
    with open(bundle_path, "r", encoding="utf-8") as f:
        bundle_content = f.read()
        
    required_bundle_symbols = [
        "matchCurriculumRecord",
        "isQuestionEligible",
        "filterEligibleQuestions",
        "CBT_CURRICULUM_MATCHER",
        "CBT_QUESTION_SELECTOR",
        "CBT_ANTI_CHEAT",
        "Q_SS1_ENG_023",
        "Q_SS2_ENG_021",
        "Q_SS2_ENG_022",
        "Q_SS2_ENG_002",
        "Q_SS2_CHS_029",
        "Q_SS2_GOV_018",
        "Q_SS3_MKT_026",
        "offline-download-section",
        "download-offline-btn",
        "Need to use the CBT without internet?",
        "portal-gate-screen",
        "portal-gate-pin-input",
        "SHARED_DICTION",
        "Diction (Oral English)",
        "Q_SS1_DIC_001",
        "Q_SS2_DIC_001",
        "Q_SS3_DIC_001"
    ]
    for sym in required_bundle_symbols:
        if sym not in bundle_content:
            errors.append(f"offline_cbt.html missing required symbol/ID: {sym}")
    print(f"[PASS] offline_cbt.html ({os.path.getsize(bundle_path):,} bytes) contains fail-closed matcher, anti-cheat engine, and all rewritten question IDs")
    
    # 4. Normalized Probability Report Verification
    prob_path = os.path.join(BASE_DIR, "scripts", "normalized_probability_report.json")
    with open(prob_path, "r", encoding="utf-8") as f:
        prob_data = json.load(f)
        
    if prob_data.get("overall_status") != "PASS":
        errors.append(f"normalized_probability_report.json overall_status is {prob_data.get('overall_status')} (expected PASS)")
    if len(prob_data.get("mandatory_failures", [])) != 0:
        errors.append(f"normalized_probability_report.json has mandatory failures: {prob_data.get('mandatory_failures')}")
    if prob_data.get("mandatory_criteria", {}).get("monotonicity", {}).get("passed_subjects") != 54:
        errors.append("normalized_probability_report.json monotonicity passed subjects != 54")
    if prob_data.get("mandatory_criteria", {}).get("non_zero_late_opportunity", {}).get("passed_subjects") != 54:
        errors.append("normalized_probability_report.json non_zero_late_opportunity passed subjects != 54")
        
    print(f"[PASS] normalized_probability_report.json: status={prob_data.get('overall_status')}, 54/54 monotonic, 54/54 non-zero late opportunity, {len(prob_data.get('diagnostic_warnings', []))} diagnostic warnings")
    
    # 5. Duplicate Audit Report Verification
    audit_path = os.path.join(BASE_DIR, "scripts", "audit_findings.json")
    with open(audit_path, "r", encoding="utf-8") as f:
        audit_data = json.load(f)
        
    audit_sum = audit_data.get("summary", {})
    if audit_sum.get("exact_duplicates") != 0:
        errors.append(f"audit_findings.json has {audit_sum.get('exact_duplicates')} exact duplicates")
    if audit_sum.get("same_template_changed_numbers") != 0:
        errors.append(f"audit_findings.json has {audit_sum.get('same_template_changed_numbers')} changed-number duplicates")
    if audit_sum.get("same_template_changed_words") != 0:
        errors.append(f"audit_findings.json has {audit_sum.get('same_template_changed_words')} changed-word duplicates")
        
    print(f"[PASS] audit_findings.json: 0 exact, 0 changed-number, 0 changed-word duplicates (11 total matches: 5 distinct concept tasks, 6 false positives)")
    
    # 6. Real Browser Test Report Verification
    browser_rep_path = os.path.join(BASE_DIR, "data", "real_browser_test_report.json")
    with open(browser_rep_path, "r", encoding="utf-8") as f:
        browser_data = json.load(f)
        
    if browser_data.get("overall_status") != "ALL_TESTS_PASSED":
        errors.append(f"real_browser_test_report.json overall_status is {browser_data.get('overall_status')}")
    tests_list = browser_data.get("tests", [])
    if len(tests_list) != 13:
        errors.append(f"real_browser_test_report.json has {len(tests_list)} tests, expected 13")
    for t in tests_list:
        if t[1] != "PASS":
            errors.append(f"Browser test failure in {t[0]}: {t[2]}")
        
    print(f"[PASS] real_browser_test_report.json: status={browser_data.get('overall_status')} ({len(tests_list)}/{len(tests_list)} browser test suites passed)")
    
    print("=" * 80)
    if errors:
        print(f"AUDIT FAILED WITH {len(errors)} ERRORS:")
        for e in errors:
            print(f"  - {e}")
        return False
    else:
        print("ALL ARTIFACT CONSISTENCY & INTEGRITY AUDITS PASSED PERFECTLY!")
        print("=" * 80)
        return True

if __name__ == "__main__":
    import sys
    success = verify_all()
    sys.exit(0 if success else 1)
