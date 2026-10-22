import json
import os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Define exact replacements
replacements = {
    # 1. Q_SS1_ENG_023 (SS1 English Language Week 9, key C)
    "Q_SS1_ENG_023": {
        "question_text": "Identify the correct abstract noun suffix added to the base adjective 'accurate' to denote the quality of being free from error:",
        "options": {
            "A": "-ness, yielding accurateness",
            "B": "-ly, yielding accurately",
            "C": "-acy, yielding accuracy",
            "D": "-tion, yielding accuration"
        },
        "correct_option": "C",
        "short_teacher_explanation": "Adding the derivational suffix '-acy' to the adjective 'accurate' forms the standard abstract noun 'accuracy'."
    },
    # 2. Q_SS2_ENG_021 (SS2 English Language Week 8, key A)
    "Q_SS2_ENG_021": {
        "question_text": "Which of the following sentences correctly applies the plural form of the compound noun 'mother-in-law'?",
        "options": {
            "A": "Both mothers-in-law attended the family graduation celebration together.",
            "B": "Both mother-in-laws attended the family graduation celebration together.",
            "C": "Both mothers-in-laws attended the family graduation celebration together.",
            "D": "Both mother-ins-law attended the family graduation celebration together."
        },
        "correct_option": "A",
        "short_teacher_explanation": "In compound nouns formed with a noun and a prepositional phrase, the principal noun takes the plural inflection (mothers-in-law)."
    },
    # 3. Q_SS2_ENG_022 (SS2 English Language Week 8, key A)
    "Q_SS2_ENG_022": {
        "question_text": "The economic council held an emergency meeting to evaluate potential solutions to the ongoing financial ________ facing the manufacturing sector.",
        "options": {
            "A": "crises",
            "B": "crisises",
            "C": "crisis",
            "D": "crisies"
        },
        "correct_option": "A",
        "short_teacher_explanation": "The irregular plural of the Greek-derived noun 'crisis' is 'crises'."
    },
    # 4. Q_SS2_ENG_002 (SS2 English Language Week 1, key C)
    "Q_SS2_ENG_002": {
        "question_text": "Complete the sentence with the appropriate nominal form: 'The prolonged dry spell caused a distressing ________ of potable water in the community.'",
        "options": {
            "A": "scarcehood",
            "B": "scarcenessly",
            "C": "scarcity",
            "D": "scarcement"
        },
        "correct_option": "C",
        "short_teacher_explanation": "The abstract noun formed from the adjective 'scarce' is 'scarcity'."
    },
    # 5. Q_SS2_CHS_029 (SS2 Citizenship and Heritage Studies Week 10, key D)
    "Q_SS2_CHS_029": {
        "question_text": "The statutory federal institution in Nigeria responsible for receiving, organizing, and preserving historical government records, treaties, and public gazettes for research is the:",
        "options": {
            "A": "Federal Road Safety Corps",
            "B": "National Bureau of Statistics",
            "C": "Central Bank of Nigeria",
            "D": "National Archives of Nigeria"
        },
        "correct_option": "D",
        "short_teacher_explanation": "The National Archives of Nigeria holds statutory custody of non-current public records, gazettes, and historical state documents."
    },
    # 6. Q_SS2_GOV_018 (SS2 Government Week 6, key B)
    "Q_SS2_GOV_018": {
        "question_text": "Military plotters in Nigeria frequently justified seizing political power from civilian administrations on the pretext of:",
        "options": {
            "A": "Excessive transparency and financial discipline in government ministries",
            "B": "Electoral malpractices and political crises in the First Republic",
            "C": "Implementation of universal secondary education across rural districts",
            "D": "Rapid growth in agricultural production and food security"
        },
        "correct_option": "B",
        "short_teacher_explanation": "Military coups in Nigeria were commonly rationalized by citing political crises, electoral malpractices, corruption, and breakdown of public order."
    },
    # 7. Q_SS3_MKT_026 (SS3 Marketing Week 9, key B)
    "Q_SS3_MKT_026": {
        "question_text": "When an indigenous quick-service restaurant enterprise expands internationally by granting independent foreign operators the turnkey right to use its proven business format, recipes, brand identity, and operating manual for a fee, it is practicing:",
        "options": {
            "A": "Direct exporting",
            "B": "Business-format franchising",
            "C": "Statutory dumping",
            "D": "Foreign acquisition"
        },
        "correct_option": "B",
        "short_teacher_explanation": "Business-format franchising grants the franchisee the complete turnkey operating system, trademark, and recipes in exchange for ongoing fees."
    }
}

banks = [
    ("SS1", "question_bank_ss1.json"),
    ("SS2", "question_bank_ss2.json"),
    ("SS3", "question_bank_ss3.json")
]

updated_count = 0

for cls, filename in banks:
    filepath = os.path.join(base_dir, "data", filename)
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    changed = False
    for subj, qlist in data.items():
        for q in qlist:
            qid = q.get("id")
            if qid in replacements:
                rep = replacements[qid]
                q["question_text"] = rep["question_text"]
                q["options"] = rep["options"]
                q["correct_option"] = rep["correct_option"]
                q["short_teacher_explanation"] = rep["short_teacher_explanation"]
                if "explanation" in q:
                    q["explanation"] = rep["short_teacher_explanation"]
                print(f"[{cls}] Updated {qid} ({subj}) -> Key {rep['correct_option']}")
                updated_count += 1
                changed = True

    if changed:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Saved changes to {filepath}")

print(f"\nTotal questions successfully rewritten and updated: {updated_count}/7")
