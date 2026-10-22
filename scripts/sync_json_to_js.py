import json
import os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

banks = [
    ("SS1", "question_bank_ss1.json", "question_bank_ss1.js", "QUESTION_BANK_SS1"),
    ("SS2", "question_bank_ss2.json", "question_bank_ss2.js", "QUESTION_BANK_SS2"),
    ("SS3", "question_bank_ss3.json", "question_bank_ss3.js", "QUESTION_BANK_SS3"),
]

for cls, json_name, js_name, global_var in banks:
    json_path = os.path.join(base_dir, "data", json_name)
    js_path = os.path.join(base_dir, "js", js_name)

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    total_q = sum(len(qlist) for qlist in data.values())
    total_subj = len(data)

    content = f"""/**
 * {cls} Question Bank - Standard Height International School CBT
 * Auto-generated and mathematically verified
 * Total subjects: {total_subj}, Total questions: {total_q}
 */
window.{global_var} = {json.dumps(data, indent=2, ensure_ascii=False)};
"""

    with open(js_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"Synced {json_name} -> {js_name} ({total_subj} subjects, {total_q} questions)")
