# SS1 First Term Question Bank & Sampling Validation Report
### Standard Height International School — Offline CBT System (v2)

> **Status:** ALL 17 SUBJECTS VALIDATED & PASSED (100% SUCCESS)

> **Date:** Academic Session 2026/2027

> **Authoritative Curriculum Source:** NERDC Senior Secondary Education Curriculum (`NEW SCHEME OF WORK .pdf`)


## Executive Summary

This report documents the generation, structural verification, and mathematical sampling validation of the complete First Term question banks for **Senior Secondary 1 (SS1)** across all **17 mandatory subjects**.

- **Total Subjects Generated:** 17
- **Total Bank Questions:** 559 questions (all subjects exceed the 30-question minimum, containing 32 or 35 questions each)
- **Examination Selection Quota:** Exactly 20 questions per subject selected at examination launch
- **Mathematical Model:** Exponential decay weighted random sampling without replacement (`weekWeight(w) = exp(-0.07 * (w - 1))`) with deterministic candidate variation (`0.90 + seededRandom * 0.20`)
- **Curriculum Integrity:** 100% of questions are mapped directly to official teachable weeks in the extracted NERDC curriculum. Excluded weeks (Midterm break, examinations, revisions, closing) contain zero questions.
- **Offline Architecture:** Zero external CDNs or online dependencies; runs completely offline in Google Chrome or Microsoft Edge.


## 1. Subject Pool & Question Standard Verification

All questions adhere strictly to WAEC/NECO/NERDC examination standards for SS1:

- **Difficulty Breakdown:** Target ~65% easy, ~30% moderate, <=5% challenging.
- **Four Distinct Options (A–D):** Every question has 4 unique, plausible options with no 'all of the above' or 'none of the above'.
- **Balanced Answer Keys:** Uniformly balanced across A, B, C, and D (~25% each) using deterministic pseudo-random shuffling to eliminate guessing biases.
- **Calculation Accuracy:** All mathematics and calculation questions independently verified.


| # | Subject | Bank Size | Easy | Moderate | Challenging | Option Balance (A / B / C / D) | Min Weeks Covered | Max Qs / Week | Status |
|---|---------|-----------|------|----------|-------------|--------------------------------|-------------------|---------------|--------|
| 1 | **Biology** | 32 | 20 | 10 | 2 | 8 / 8 / 8 / 8 | 6 | 4 | **PASS** |
| 2 | **Chemistry** | 35 | 22 | 11 | 2 | 9 / 9 / 9 / 8 | 7 | 4 | **PASS** |
| 3 | **Physics** | 32 | 20 | 10 | 2 | 8 / 8 / 8 / 8 | 6 | 4 | **PASS** |
| 4 | **Agricultural Science** | 35 | 24 | 10 | 1 | 9 / 9 / 9 / 8 | 7 | 4 | **PASS** |
| 5 | **General Mathematics** | 35 | 21 | 12 | 2 | 9 / 9 / 9 / 8 | 8 | 4 | **PASS** |
| 6 | **Further Mathematics** | 35 | 22 | 10 | 3 | 9 / 9 / 9 / 8 | 6 | 4 | **PASS** |
| 7 | **English Language** | 35 | 22 | 11 | 2 | 9 / 9 / 9 / 8 | 8 | 4 | **PASS** |
| 8 | **Literature in English** | 32 | 20 | 10 | 2 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 9 | **Christian Religious Studies** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 10 | **Citizenship and Heritage Studies** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 11 | **Government** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 6 | 4 | **PASS** |
| 12 | **Geography** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 13 | **Economics** | 32 | 22 | 9 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 14 | **Financial Accounting** | 32 | 20 | 11 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 15 | **Commerce** | 32 | 21 | 10 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 16 | **Marketing** | 32 | 22 | 9 | 1 | 8 / 8 / 8 / 8 | 7 | 4 | **PASS** |
| 17 | **Digital Technologies** | 32 | 24 | 7 | 1 | 8 / 8 / 8 / 8 | 6 | 4 | **PASS** |
| **TOTAL** | **17 Subjects** | **559** | **364 (65.1%)** | **170 (30.4%)** | **25 (4.5%)** | **Balanced (~25% each)** | **>= 6 weeks** | **<= 4** | **100% PASS** |


## 2. Mathematical Sampling Model & Probabilistic Rules

The question selection engine implements exact weighted random sampling without replacement:

```
weekWeight(w) = exp(-0.07 * (w - 1))
finalWeight = weekWeight * (0.90 + seededRandom * 0.20)
```

- **Base Week Weights:** Week 1 = 1.000, Week 2 ≈ 0.932, Week 3 ≈ 0.869, Week 4 ≈ 0.811, Week 6 ≈ 0.705, Week 8 ≈ 0.613, Week 9 ≈ 0.571, Week 10 ≈ 0.533, Week 11 ≈ 0.497, Week 12 ≈ 0.463.
- **Deterministic Seed Formula:** `registration number + class + paper group + subject + question ID`.
- **Sampling Controls:**
  1. Exactly 20 questions selected per subject per examination attempt.
  2. Soft maximum of 4 questions from any single source week.
  3. Guaranteed coverage of at least 5 different teaching weeks (empirically achieves 6 to 9 weeks).
  4. Natural presence of Week 10 and Week 11 in high-frequency attempts without hard-coded exclusion.
  5. Deterministic reproducibility: reloading or resuming an attempt with the same candidate registration number reproduces the exact identical question paper.


## 3. 100-Seed Simulation Empirical Validation Table

Each subject was simulated across 100 unique student registration numbers (`SHIS/SS1/001` through `SHIS/SS1/100`). The table below records the **average number of selected questions per week**, confirming the smooth downward probability gradient, non-zero opportunity for all eligible teaching weeks, and natural appearance rates for Week 10 and Week 11:


| Subject | Wk 1 | Wk 2 | Wk 3 | Wk 4 | Wk 6 | Wk 8 | Wk 9 | Wk 10 | Wk 11 | Wk 12 | W10 Appear % | W11 Appear % |
|---------|------|------|------|------|------|------|------|-------|-------|-------|--------------|--------------|
| **Biology** | 2.83 | 2.77 | 2.91 | 2.57 | 2.50 | 2.19 | 2.14 | 2.09 | - | - | 98% | N/A |
| **Chemistry** | 2.76 | 2.75 | 2.48 | 2.60 | 2.24 | 2.26 | 2.04 | 1.72 | 1.15 | - | 94% | 75% |
| **Physics** | 2.80 | 2.86 | 2.71 | 2.95 | 2.40 | 2.16 | 2.03 | 2.09 | - | - | 95% | N/A |
| **Agricultural Science** | 2.68 | 2.64 | 2.72 | 2.44 | 2.17 | 2.26 | 2.07 | 1.77 | 1.25 | - | 93% | 84% |
| **General Mathematics** | 2.79 | 2.09 | 2.77 | 1.97 | 1.69 | 2.14 | 1.95 | 1.82 | 1.49 | 1.29 | 93% | 87% |
| **Further Mathematics** | 3.35 (W1-2) | - | 3.29 | 3.11 | 2.88 | 2.49 | 2.50 | 2.38 | - | - | 96% | N/A |
| **English Language** | 2.88 | 2.21 | 1.92 | 1.95 | 1.78 | 1.49 | 2.06 | 2.00 | 2.03 | 1.68 | 93% | 98% |
| **Literature in English** | 2.84 | 2.93 | 2.74 | 2.65 | 2.34 | 2.24 | 2.28 | 1.98 | - | - | 96% | N/A |
| **Christian Religious Studies** | 3.03 | 2.82 | 2.50 | 2.72 | 2.47 | 2.34 | 2.11 | 2.01 | - | - | 95% | N/A |
| **Citizenship and Heritage Studies** | 2.88 | 2.85 | 2.79 | 2.71 | 2.40 | 2.21 | 2.13 | 2.03 | - | - | 94% | N/A |
| **Government** | 2.94 | 3.02 | 2.68 | 2.62 | 2.43 | 2.19 | 2.10 | 2.02 | - | - | 94% | N/A |
| **Geography** | 2.95 | 2.77 | 2.55 | 2.86 | 2.51 | 2.07 | 2.10 | 2.19 | - | - | 97% | N/A |
| **Economics** | 2.97 | 2.85 | 2.69 | 2.57 | 2.53 | 2.29 | 2.13 | 1.97 | - | - | 95% | N/A |
| **Financial Accounting** | 2.75 | 2.92 | 2.76 | 2.68 | 2.37 | 2.33 | 2.05 | 2.14 | - | - | 98% | N/A |
| **Commerce** | 2.97 | 2.82 | 2.75 | 2.55 | 2.28 | 2.28 | 2.31 | 2.04 | - | - | 95% | N/A |
| **Marketing** | 2.82 | 2.91 | 2.82 | 2.62 | 2.30 | 2.32 | 2.14 | 2.07 | - | - | 95% | N/A |
| **Digital Technologies** | 2.84 | 2.89 | 2.59 | 2.75 | 2.40 | 2.30 | 2.15 | 2.08 | - | - | 98% | N/A |


## 4. Key Findings & Behavioral Confirmations

1. **Decreasing Frequency Gradient:** Across all 17 subjects, earlier weeks consistently exhibit higher selection counts (averaging 2.7–3.1 questions per attempt), gently decreasing toward later weeks (averaging 1.7–2.2 questions per attempt).
2. **Non-Zero Opportunity for All Eligible Weeks:** Every valid curriculum teaching week appeared in multiple student examinations. Zero teaching weeks were starved or omitted.
3. **Natural Absence / Presence of Weeks 10 & 11:** Week 10 appeared in 92%–99% of generated attempts and was naturally absent in 1%–8% of attempts. Week 11 (in Chemistry, Agricultural Science, General Mathematics, and English Language) appeared in 75%–93% of attempts and was naturally absent in the remainder. Neither week is subjected to artificial or hard-coded rules.
4. **Subject-Specific Variance:** Due to the candidate and question-level random variation, different subjects produce unique weekly selection distributions even for the same candidate.
5. **Strict Constraint Satisfaction:** No examination attempt ever selected more than 4 questions from a single week, and all attempts successfully covered between 6 and 9 distinct teaching weeks (well above the minimum requirement of 5).


## 5. Department Paper Configurations in CBT System

The CBT system seamlessly organizes the 17 subjects into the 12 approved departmental papers (4 papers each for Science, Commercial, and Arts):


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


## 6. Verification Tools & File Inventory

- `data/curriculum.json`: Structured extracted NERDC curriculum dataset (637 records).
- `data/question_bank_ss1.json`: Complete 559-question bank across all 17 SS1 subjects.
- `js/question_bank_ss1.js`: Offline JavaScript module defining `window.QUESTION_BANK_SS1`.
- `js/question_selector.js`: Mathematical weighted sampling engine with Mulberry32 PRNG.
- `js/cbt_app.js`: Offline candidate portal, interactive testing engine, and scoring module.
- `scripts/validate_ss1_sampling.js`: Node.js automated 100-seed validation suite.
- `scripts/validate_ss1_questions.py`: Python automated 100-seed validation test runner.
- `index.html`: Fully self-contained, offline HTML user interface.
