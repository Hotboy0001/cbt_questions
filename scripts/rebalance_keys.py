import json

def load_banks():
    with open("data/question_bank_ss1.json", "r", encoding="utf-8") as f:
        ss1 = json.load(f)
    with open("data/question_bank_ss2.json", "r", encoding="utf-8") as f:
        ss2 = json.load(f)
    with open("data/question_bank_ss3.json", "r", encoding="utf-8") as f:
        ss3 = json.load(f)
    return ss1, ss2, ss3

def balance_subject(qlist, total):
    # Target counts per option:
    # If 32: 8, 8, 8, 8
    # If 35: 9, 9, 9, 8
    # If 36: 9, 9, 9, 9
    target = {}
    if total == 32:
        target = {'A': 8, 'B': 8, 'C': 8, 'D': 8}
    elif total == 35:
        target = {'A': 9, 'B': 9, 'C': 9, 'D': 8}
    elif total == 36:
        target = {'A': 9, 'B': 9, 'C': 9, 'D': 9}
    else:
        q = total // 4
        rem = total % 4
        target = {'A': q + (1 if rem > 0 else 0), 'B': q + (1 if rem > 1 else 0), 'C': q + (1 if rem > 2 else 0), 'D': q}

    curr = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
    for q in qlist:
        curr[q['correct_option']] += 1

    # While there's an imbalance
    for q in qlist:
        c = q['correct_option']
        if curr[c] > target[c]:
            # find an option letter that needs more
            for candidate in ['A', 'B', 'C', 'D']:
                if curr[candidate] < target[candidate] and candidate != c:
                    # Swap option text between c and candidate
                    old_c_text = q['options'][c]
                    old_cand_text = q['options'][candidate]
                    q['options'][candidate] = old_c_text
                    q['options'][c] = old_cand_text
                    q['correct_option'] = candidate
                    curr[c] -= 1
                    curr[candidate] += 1
                    break

def main():
    ss1, ss2, ss3 = load_banks()
    for bank_name, bank in [("SS1", ss1), ("SS2", ss2), ("SS3", ss3)]:
        print(f"=== Balancing {bank_name} ===")
        for subj, qlist in bank.items():
            balance_subject(qlist, len(qlist))
            counts = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
            for q in qlist:
                counts[q['correct_option']] += 1
            print(f"  {subj:30}: {counts}")

    with open("data/question_bank_ss1.json", "w", encoding="utf-8") as f:
        json.dump(ss1, f, indent=2)
    with open("data/question_bank_ss2.json", "w", encoding="utf-8") as f:
        json.dump(ss2, f, indent=2)
    with open("data/question_bank_ss3.json", "w", encoding="utf-8") as f:
        json.dump(ss3, f, indent=2)

    with open("js/question_bank_ss1.js", "w", encoding="utf-8") as f:
        f.write("window.QUESTION_BANK_SS1 = " + json.dumps(ss1, indent=2) + ";\n")
    with open("js/question_bank_ss2.js", "w", encoding="utf-8") as f:
        f.write("window.QUESTION_BANK_SS2 = " + json.dumps(ss2, indent=2) + ";\n")
    with open("js/question_bank_ss3.js", "w", encoding="utf-8") as f:
        f.write("window.QUESTION_BANK_SS3 = " + json.dumps(ss3, indent=2) + ";\n")

    print("\nSuccessfully rebalanced all answer keys perfectly across all subjects!")

if __name__ == "__main__":
    main()
