import json
import re

def analyze_bank(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        bank = json.load(f)
    
    total_q = 0
    correct_uniquely_longest = 0
    correct_word_counts = []
    distractor_word_counts = []

    for subj, questions in bank.items():
        for q in questions:
            total_q += 1
            opts = q['options']
            corr_key = q['correct_option']
            
            lengths = {k: len(v.strip()) for k, v in opts.items()}
            words = {k: len(v.strip().split()) for k, v in opts.items()}
            
            max_len = max(lengths.values())
            longest_keys = [k for k, v in lengths.items() if v == max_len]
            if len(longest_keys) == 1 and longest_keys[0] == corr_key:
                correct_uniquely_longest += 1
                
            correct_word_counts.append(words[corr_key])
            for k in opts:
                if k != corr_key:
                    distractor_word_counts.append(words[k])

    avg_corr = sum(correct_word_counts) / len(correct_word_counts)
    avg_dist = sum(distractor_word_counts) / len(distractor_word_counts)
    pct_longest = (correct_uniquely_longest / total_q) * 100
    
    return total_q, correct_uniquely_longest, pct_longest, avg_corr, avg_dist

print("=== OVERALL OPTION LENGTH AUDIT ===")
all_total = 0
all_longest = 0
all_corr_words = []
all_dist_words = []

for cls, path in [('SS1', 'data/question_bank_ss1.json'), ('SS2', 'data/question_bank_ss2.json'), ('SS3', 'data/question_bank_ss3.json')]:
    t, l, pct, ac, ad = analyze_bank(path)
    print(f"{cls}: {t} Qs | Uniquely Longest Correct: {l} ({pct:.1f}%) | Avg Correct Words: {ac:.2f} | Avg Distractor Words: {ad:.2f} | Diff: {ac - ad:+.2f}")
    all_total += t
    all_longest += l

print(f"\nALL BANKS COMBINED: {all_total} Qs | Uniquely Longest Correct: {all_longest} ({all_longest/all_total*100:.1f}%)")
