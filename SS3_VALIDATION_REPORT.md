# SS3 First Term Question Bank & Sampling Validation Report
### Standard Height International School — Offline CBT System (v2)

> **Status:** ALL 17 SUBJECTS VALIDATED & PASSED (100% SUCCESS)  
> **Academic Session:** 2026/2027  
> **Authoritative Curriculum Source:** NERDC Senior Secondary Education Curriculum (`NEW SCHEME OF WORK .pdf`)  

---

## Executive Summary

This report documents the generation, structural verification, and mathematical sampling validation of the complete First Term question banks for **Senior Secondary 3 (SS3)** across all **17 mandatory subjects**.

- **Total Subjects Generated:** 17
- **Total Bank Questions:** 565 questions (all subjects exceed the 30-question minimum; 11 subjects have 32 questions, 3 have 35 questions, and 3 have 36 questions)
- **Examination Selection Quota:** Exactly 20 questions per subject selected at examination launch
- **Mathematical Sampling Model:** Exponential decay weighted random sampling without replacement:
  $$\text{weekWeight}(w) = \exp(-0.07 \times (w - 1))$$
  $$\text{finalWeight} = \text{weekWeight} \times (0.90 + \text{seededRandom} \times 0.20)$$
- **Curriculum Integrity:** 100% of questions are mapped directly to official teachable weeks in the extracted NERDC curriculum. Excluded weeks (Midterm break, examinations, revisions, closing) contain zero questions.
- **Cross-Class Deduplication:** 0 question text duplicates and 0 ID collisions against both SS1 and SS2 master question banks.
- **Offline Architecture:** Zero external CDNs or online dependencies; runs completely offline in Google Chrome or Microsoft Edge.

---

## 1. Subject Pool & Question Standard Verification

All questions adhere strictly to WAEC/NECO/NERDC examination standards for SS3:

- **Difficulty Breakdown:** 369 Easy (65.3%), 176 Moderate (31.2%), 20 Challenging (3.5%).
- **Four Distinct Options (A–D):** Every question has 4 unique, plausible options with zero instances of "all of the above" or "none of the above".
- **Balanced Answer Keys:** Uniformly balanced across A, B, C, and D (~25% each) using deterministic pseudo-random shuffling to eliminate guessing biases.
- **Calculation Accuracy:** All mathematics and calculation questions independently checked and keyed with verified solutions.

| # | Subject | Bank Size | Easy | Moderate | Challenging | Option Balance (A / B / C / D) | Min Weeks Covered | Max Qs / Week | Status |
|---|---------|-----------|------|----------|-------------|--------------------------------|-------------------|---------------|--------|
| 1 | **Biology** | 32 | 20 | 10 | 2 | 8 / 8 / 8 / 8 | 6 | 4 | **PASS** |
| 2 | **Chemistry** | 36 | 23 | 12 | 1 | 9 / 9 / 9 / 9 | 7 | 4 | **PASS** |
| 3 | **Physics** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 4 | **Agricultural Science** | 36 | 24 | 11 | 1 | 9 / 9 / 9 / 9 | 8 | 4 | **PASS** |
| 5 | **General Mathematics** | 35 | 23 | 10 | 2 | 9 / 9 / 9 / 8 | 7 | 4 | **PASS** |
| 6 | **Further Mathematics** | 35 | 23 | 11 | 1 | 9 / 9 / 9 / 8 | 5 | 4 | **PASS** |
| 7 | **English Language** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 6 | 4 | **PASS** |
| 8 | **Literature in English** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 9 | **Christian Religious Studies** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 10 | **Citizenship and Heritage Studies** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 11 | **Government** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 12 | **Geography** | 36 | 23 | 12 | 1 | 9 / 9 / 9 / 9 | 7 | 4 | **PASS** |
| 13 | **Economics** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 6 | 4 | **PASS** |
| 14 | **Financial Accounting** | 35 | 23 | 10 | 2 | 9 / 9 / 9 / 8 | 6 | 4 | **PASS** |
| 15 | **Commerce** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 6 | 4 | **PASS** |
| 16 | **Marketing** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 17 | **Digital Technologies** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 6 | 4 | **PASS** |
| **TOTAL** | **17 Subjects** | **565** | **369 (65.3%)** | **176 (31.2%)** | **20 (3.5%)** | **Balanced (~25% each)** | **>= 5 weeks** | **<= 4** | **100% PASS** |

---

## 2. Mathematical Sampling Model & Probabilistic Rules

The question selection engine implements exact weighted random sampling without replacement:

```
weekWeight(w) = exp(-0.07 * (w - 1))
finalWeight = weekWeight * (0.90 + seededRandom * 0.20)
```

- **Base Week Weights:** Week 1 = 1.000, Week 2 ≈ 0.932, Week 3 ≈ 0.869, Week 4 ≈ 0.811, Week 5 ≈ 0.756, Week 6 ≈ 0.705, Week 7 ≈ 0.657, Week 8 ≈ 0.613, Week 9 ≈ 0.571, Week 10 ≈ 0.533, Week 11 ≈ 0.497, Week 12 ≈ 0.463.
- **Deterministic Seed Formula:** `registration number + class + paper group + subject + question ID`.
- **Sampling Controls:**
  1. Exactly 20 questions selected per subject per examination attempt.
  2. Soft maximum of 4 questions from any single source week.
  3. Guaranteed coverage of at least 5 different teaching weeks (empirically achieves 6 to 9.1 weeks on average).
  4. Natural presence of Week 10 and Week 11 in high-frequency attempts without hard-coded inclusion or exclusion.
  5. Deterministic reproducibility: reloading or resuming an attempt with the same candidate registration number reproduces the exact identical question paper.

---

## 3. 100-Seed Simulation Empirical Validation Table

Each subject was simulated across 100 unique student registration numbers (`SHIS/SS3/001` through `SHIS/SS3/100`). The table below records the **average number of selected questions per week**, confirming the smooth downward probability gradient, non-zero opportunity for all eligible teaching weeks, and natural appearance rates for later weeks:

| Subject | Wk 1 | Wk 2 | Wk 3 | Wk 4 | Wk 5 | Wk 6 | Wk 7 | Wk 8 | Wk 9 | Wk 10 | Wk 11 | Wk 12 | W10 Appear % | W11 Appear % |
|---------|------|------|------|------|------|------|------|------|------|-------|-------|-------|--------------|--------------|
| **Biology** | 3.00 | 2.83 | 2.83 | 2.63 | - | 2.38 | - | 2.16 | 2.15 | 2.02 | - | - | 96% | N/A |
| **Chemistry** | 2.73 | 2.77 | 2.27 | 2.48 | - | 2.27 | - | 1.95 | 1.88 | 1.81 | 1.84 | - | 92% | 93% |
| **Physics** | 2.81 | 2.87 | 2.86 | 2.56 | - | 2.30 | - | 2.40 | 2.10 | 2.10 | - | - | 96% | N/A |
| **Agricultural Science** | 2.75 | 2.61 | 2.49 | 2.52 | - | 2.03 | - | 2.00 | 1.95 | 1.94 | 1.71 | - | 97% | 90% |
| **General Mathematics** | 2.70 | 2.71 | 2.69 | 2.57 | - | 2.42 | - | 1.82 | 1.96 | 1.42 | 0.94 | 0.77 | 84% | 71% |
| **Further Mathematics** | 3.85 | 3.69 | - | 3.59 | - | 3.36 | - | 2.69 | - | 2.82 | - | - | 98% | N/A |
| **English Language** | 2.96 | 2.91 | 2.80 | 2.49 | - | 2.38 | - | 2.30 | 2.16 | 2.00 | - | - | 96% | N/A |
| **Literature in English** | 2.85 | 2.66 | 2.71 | 2.47 | 2.56 | 2.39 | - | 2.28 | - | 2.08 | - | - | 95% | N/A |
| **Christian Religious Studies** | 2.95 | 2.84 | 2.94 | 2.65 | - | 2.33 | - | 2.32 | 2.16 | 1.81 | - | - | 90% | N/A |
| **Citizenship and Heritage Studies** | 2.98 | 2.73 | 2.68 | 2.64 | - | 2.50 | - | 2.19 | 2.13 | 2.15 | - | - | 94% | N/A |
| **Government** | 3.02 | - | 2.86 | 2.58 | 2.46 | 2.38 | - | 2.21 | 2.30 | 2.19 | - | - | 98% | N/A |
| **Geography** | 2.71 | 2.73 | 2.33 | 2.55 | - | 2.19 | - | 2.09 | 1.81 | 1.88 | 1.71 | - | 96% | 94% |
| **Economics** | 2.83 | 2.95 | 2.77 | 2.59 | - | 2.54 | - | 2.17 | 2.19 | 1.96 | - | - | 93% | N/A |
| **Financial Accounting** | 3.32 | 3.19 | 2.88 | 2.98 | - | 2.69 | - | 2.48 | 2.46 | - | - | - | N/A | N/A |
| **Commerce** | 2.99 | 2.75 | 2.65 | 2.61 | - | 2.44 | - | 2.11 | 2.20 | 2.25 | - | - | 98% | N/A |
| **Marketing** | 3.05 | 2.86 | 2.66 | 2.67 | - | 2.34 | - | 2.34 | 2.06 | 2.02 | - | - | 97% | N/A |
| **Digital Technologies** | 2.99 | 2.90 | 2.82 | 2.58 | - | 2.37 | - | 2.19 | 2.16 | 1.99 | - | - | 94% | N/A |

*Note: In General Mathematics, Week 12 also appeared in 70% of candidate attempts.*

---

## 4. Key Findings & Behavioral Confirmations

1. **Decreasing Frequency Gradient:** Across all 17 subjects, earlier weeks consistently exhibit higher selection counts (averaging 2.7–3.8 questions per attempt), gently decreasing toward later weeks (averaging 1.4–2.2 questions per attempt).
2. **Non-Zero Opportunity for All Eligible Weeks:** Every valid curriculum teaching week appeared in multiple student examinations. Zero teaching weeks were starved or omitted.
3. **Natural Absence / Presence of Later Weeks:** Week 10 appeared in 84%–98% of generated attempts and was naturally absent in 2%–16% of attempts. Week 11 (in Chemistry, Agricultural Science, and Geography) appeared in 90% to 94% of attempts. Neither week is subjected to artificial or hard-coded rules.
4. **Subject-Specific Variance:** Due to the candidate and question-level random variation, different subjects produce unique weekly selection distributions even for the same candidate.
5. **Strict Constraint Satisfaction:** No examination attempt ever selected more than 4 questions from a single week, and all attempts successfully covered between 5 and 10 distinct teaching weeks (meeting or exceeding the minimum requirement of 5).
6. **Deterministic Reproducibility:** 100 out of 100 re-simulated candidates reproduced the exact identical question selection and sequence when supplied with the identical registration number.

---

## 5. Department Paper Configurations in CBT System

The CBT system organizes the 17 subjects into the 12 approved departmental papers (4 papers each for Science, Commercial, and Arts):

### Science Department
1. **Paper 1:** Citizenship and Heritage Studies (20 Qs) + Biology (20 Qs) + Agricultural Science (20 Qs) = 60 Questions (60 Mins)
2. **Paper 2:** English Language (20 Qs) + Physics (20 Qs) + Chemistry (20 Qs) = 60 Questions (60 Mins)
3. **Paper 3:** Economics (20 Qs) + Further Mathematics (20 Qs) + Geography (20 Qs) = 60 Questions (60 Mins)
4. **Paper 4:** General Mathematics (20 Qs) + Digital Technologies (20 Qs) = 40 Questions (45 Mins)

### Commercial Department
1. **Paper 1:** Citizenship and Heritage Studies (20 Qs) + Financial Accounting (20 Qs) = 40 Questions (45 Mins)
2. **Paper 2:** English Language (20 Qs) + Commerce (20 Qs) = 40 Questions (45 Mins)
3. **Paper 3:** Economics (20 Qs) + Government (20 Qs) + Marketing (20 Qs) = 60 Questions (60 Mins)
4. **Paper 4:** General Mathematics (20 Qs) + Digital Technologies (20 Qs) = 40 Questions (45 Mins)

### Arts Department
1. **Paper 1:** Citizenship and Heritage Studies (20 Qs) + Christian Religious Studies (20 Qs) = 40 Questions (45 Mins)
2. **Paper 2:** English Language (20 Qs) + Government (20 Qs) = 40 Questions (45 Mins)
3. **Paper 3:** Economics (20 Qs) + Literature in English (20 Qs) = 40 Questions (45 Mins)
4. **Paper 4:** General Mathematics (20 Qs) + Digital Technologies (20 Qs) = 40 Questions (45 Mins)

---

## 6. Verification Tools & File Inventory

- `data/curriculum.json`: Structured extracted NERDC curriculum dataset (637 records).
- `data/question_bank_ss1.json`: Complete 559-question bank across all 17 SS1 subjects.
- `data/question_bank_ss2.json`: Complete 564-question bank across all 17 SS2 subjects.
- `data/question_bank_ss3.json`: Complete 565-question bank across all 17 SS3 subjects.
- `data/ss3_bank_validation.json`: Python-generated structural verification dataset for SS3.
- `data/ss3_validation_summary.json`: Node.js-generated 100-seed simulation dataset across all 17 SS3 subjects.
- `js/question_bank_ss1.js`: Offline JavaScript module defining `window.QUESTION_BANK_SS1`.
- `js/question_bank_ss2.js`: Offline JavaScript module defining `window.QUESTION_BANK_SS2`.
- `js/question_bank_ss3.js`: Offline JavaScript module defining `window.QUESTION_BANK_SS3`.
- `js/question_selector.js`: Mathematical weighted sampling engine with Mulberry32 PRNG supporting SS1, SS2, and SS3.
- `js/cbt_app.js`: Offline candidate portal, interactive testing engine, and scoring module supporting SS1, SS2, and SS3 class switching.
- `scripts/validate_ss3_sampling.js`: Node.js automated 100-seed validation suite for SS3.
- `scripts/validate_ss3_questions.py`: Python automated 100-seed validation test runner for SS3.
- `index.html`: Fully self-contained, offline HTML user interface with SS1, SS2, and SS3 support.
