/**
 * AUTOMATED TEST SUITE: Fail-Closed Curriculum Record Matcher & Selection Gatekeeper
 * Standard Height International School - Offline CBT System
 *
 * Verifies:
 * 1. Single-week curriculum row matching
 * 2. Ranged curriculum row matching (Weeks 1-2, 2-3, 5-6, 7-8, 9-10)
 * 3. Excluded row rejection (has_teachable_content === false)
 * 4. Missing row rejection (fail-closed)
 * 5. Subject mismatch rejection & documented alias handling
 * 6. Throwing clear configuration error on fewer than 20 eligible questions (no unfiltered fallback)
 * 7. Confirmation that excluded or unmatched questions can NEVER be selected in paper generation
 */
const fs = require('fs');
const path = require('path');

global.window = global;
require('../js/curriculum.js');
const selector = require('../js/question_selector.js');

const curriculum = global.window.CBT_CURRICULUM;
if (!Array.isArray(curriculum)) {
  console.error('FATAL: CBT_CURRICULUM not loaded');
  process.exit(1);
}

console.log('================================================================');
console.log('FAIL-CLOSED CURRICULUM MATCHER & SELECTION GATEKEEPER TEST SUITE');
console.log('================================================================\n');

let passedTests = 0;
let totalTests = 0;

function assert(condition, testName, details = '') {
  totalTests++;
  if (condition) {
    console.log(`[PASS] Test ${totalTests}: ${testName}`);
    passedTests++;
  } else {
    console.error(`[FAIL] Test ${totalTests}: ${testName}`);
    if (details) console.error(`       Details: ${details}`);
    process.exitCode = 1;
  }
}

// -----------------------------------------------------------------------------
// TEST 1: Single-Week Curriculum Row Matching
// -----------------------------------------------------------------------------
const singleWeekRes = selector.matchCurriculumRecord(curriculum, 'SS1', 'Biology', 1);
assert(
  singleWeekRes.matched === true &&
  singleWeekRes.hasTeachableContent === true &&
  singleWeekRes.record.week_start === 1 &&
  singleWeekRes.record.week_end === 1,
  'Single-week curriculum row matches exact span and has_teachable_content === true',
  JSON.stringify(singleWeekRes)
);

const singleQ = { id: 'TEST_Q1', class: 'SS1', subject: 'Biology', source_week: 1 };
assert(
  selector.isQuestionEligible(singleQ, curriculum) === true,
  'isQuestionEligible returns true for valid single-week teachable question'
);

// -----------------------------------------------------------------------------
// TEST 2: Ranged Curriculum Row Matching
// -----------------------------------------------------------------------------
// SS1 Further Mathematics Weeks 1–2
const rangedRes1 = selector.matchCurriculumRecord(curriculum, 'SS1', 'Further Mathematics', '1-2');
assert(
  rangedRes1.matched === true &&
  rangedRes1.hasTeachableContent === true &&
  rangedRes1.record.week_start === 1 &&
  rangedRes1.record.week_end === 2,
  "Ranged curriculum row matches '1-2' string against span [1, 2]",
  JSON.stringify(rangedRes1)
);

// Individual weeks within a ranged row must match inclusively
const subWeekRes = selector.matchCurriculumRecord(curriculum, 'SS1', 'Further Mathematics', 2);
assert(
  subWeekRes.matched === true &&
  subWeekRes.record.week_start <= 2 &&
  subWeekRes.record.week_end >= 2,
  'Single week 2 matches inclusively within ranged row Weeks 1-2'
);

// SS3 Further Mathematics Weeks 2–3, 5–6, 7–8
['2-3', '5-6', '7-8'].forEach(rangeStr => {
  const rRes = selector.matchCurriculumRecord(curriculum, 'SS3', 'Further Mathematics', rangeStr);
  assert(
    rRes.matched === true && rRes.hasTeachableContent === true,
    `SS3 Further Mathematics ranged row '${rangeStr}' matches correctly and is teachable`
  );
});

// -----------------------------------------------------------------------------
// TEST 3: Excluded Row Rejection (has_teachable_content === false)
// -----------------------------------------------------------------------------
// SS3 General Mathematics Week 1 is excluded (Welcome Test & Review)
const excludedRes1 = selector.matchCurriculumRecord(curriculum, 'SS3', 'General Mathematics', 1);
assert(
  excludedRes1.matched === true && excludedRes1.hasTeachableContent === false,
  'Excluded curriculum row (SS3 General Mathematics Wk 1) is matched but flagged non-teachable'
);

const excludedQ1 = { id: 'BAD_Q1', class: 'SS3', subject: 'General Mathematics', source_week: 1 };
assert(
  selector.isQuestionEligible(excludedQ1, curriculum) === false,
  'isQuestionEligible strictly rejects question from excluded week (has_teachable_content === false)'
);

// SS3 Chemistry Week 5 (Midterm Exam)
const excludedRes2 = selector.matchCurriculumRecord(curriculum, 'SS3', 'Chemistry', 5);
assert(
  excludedRes2.matched === true && excludedRes2.hasTeachableContent === false,
  'SS3 Chemistry Week 5 (Midterm Exam) is flagged non-teachable'
);

// -----------------------------------------------------------------------------
// TEST 4: Missing Row Rejection (Fail-Closed)
// -----------------------------------------------------------------------------
// Week 99 does not exist in any curriculum
const missingRes = selector.matchCurriculumRecord(curriculum, 'SS1', 'Biology', 99);
assert(
  missingRes.matched === false && missingRes.record === null,
  'Non-existent week 99 correctly yields matched === false'
);

const missingQ = { id: 'BAD_Q2', class: 'SS1', subject: 'Biology', source_week: 99 };
assert(
  selector.isQuestionEligible(missingQ, curriculum) === false,
  'isQuestionEligible strictly rejects question with no curriculum record (FAIL-CLOSED)'
);

// -----------------------------------------------------------------------------
// TEST 5: Subject Mismatch Rejection & Documented Alias Handling
// -----------------------------------------------------------------------------
// Unknown subject
const mismatchRes = selector.matchCurriculumRecord(curriculum, 'SS1', 'Astrophysics', 1);
assert(
  mismatchRes.matched === false && mismatchRes.record === null,
  'Mismatched/unregistered subject correctly yields matched === false'
);

const mismatchQ = { id: 'BAD_Q3', class: 'SS1', subject: 'Astrophysics', source_week: 1 };
assert(
  selector.isQuestionEligible(mismatchQ, curriculum) === false,
  'isQuestionEligible strictly rejects mismatched subject'
);

// Documented alias: 'Financial Accounting/Accounting' -> 'Financial Accounting'
const aliasRes = selector.matchCurriculumRecord(curriculum, 'SS1', 'Financial Accounting/Accounting', 1);
assert(
  aliasRes.matched === true && aliasRes.record.subject === 'Financial Accounting',
  "Documented alias 'Financial Accounting/Accounting' successfully normalizes to canonical 'Financial Accounting'"
);

// -----------------------------------------------------------------------------
// TEST 6: Throwing Error on Fewer Than 20 Eligible Questions (No Fallback)
// -----------------------------------------------------------------------------
const insufficientPool = [];
for (let i = 1; i <= 15; i++) {
  insufficientPool.push({
    id: `VALID_Q_${i}`,
    class: 'SS2',
    subject: 'Economics',
    source_week: 2,
    question_text: `Economics question ${i}`,
    options: { A: 'A', B: 'B', C: 'C', D: 'D' },
    correct_option: 'A'
  });
}
// Add 5 invalid/excluded questions
for (let i = 1; i <= 5; i++) {
  insufficientPool.push({
    id: `INVALID_Q_${i}`,
    class: 'SS2',
    subject: 'Economics',
    source_week: 99, // missing week
    question_text: `Invalid question ${i}`,
    options: { A: 'A', B: 'B', C: 'C', D: 'D' },
    correct_option: 'A'
  });
}

let errorThrown = false;
let errorMsg = '';
try {
  selector.filterEligibleQuestions(insufficientPool, 'SS2', 'Economics', curriculum);
} catch (e) {
  errorThrown = true;
  errorMsg = e.message;
}

assert(
  errorThrown === true &&
  errorMsg.includes('SS2') &&
  errorMsg.includes('Economics') &&
  errorMsg.includes('15') &&
  errorMsg.includes('Never falling back'),
  'filterEligibleQuestions throws descriptive error naming class and subject when < 20 eligible questions exist and never falls back',
  errorMsg
);

// -----------------------------------------------------------------------------
// TEST 7: Confirmation that Excluded or Unmatched Questions Can NEVER Be Selected
// -----------------------------------------------------------------------------
// Create a pool of 20 valid questions + 5 excluded/unmatched questions
const mixedPool = [];
// 20 valid questions across Weeks 2, 3, 4, 6
[2, 3, 4, 6].forEach(wk => {
  for (let i = 1; i <= 5; i++) {
    mixedPool.push({
      id: `VALID_WK${wk}_Q${i}`,
      class: 'SS1',
      subject: 'Economics',
      source_week: wk,
      question_text: `Valid week ${wk} question ${i}`,
      options: { A: '1', B: '2', C: '3', D: '4' },
      correct_option: 'A'
    });
  }
});
// 3 excluded questions (SS1 Economics Week 7 is Midterm Break)
for (let i = 1; i <= 3; i++) {
  mixedPool.push({
    id: `EXCLUDED_POISON_Q${i}`,
    class: 'SS1',
    subject: 'Economics',
    source_week: 7, // Week 7 is excluded Midterm Break
    question_text: `Poison question ${i}`,
    options: { A: '1', B: '2', C: '3', D: '4' },
    correct_option: 'A'
  });
}
// 2 unmatched questions
for (let i = 1; i <= 2; i++) {
  mixedPool.push({
    id: `UNMATCHED_POISON_Q${i}`,
    class: 'SS1',
    subject: 'Economics',
    source_week: 99, // Non-existent week
    question_text: `Unmatched question ${i}`,
    options: { A: '1', B: '2', C: '3', D: '4' },
    correct_option: 'A'
  });
}

// Select 20 questions using selector
const selectedQuestions = selector.selectSubjectQuestions(mixedPool, 'SHIS/TEST/001', 'SS1', 'TEST_PAPER', 'Economics');
assert(
  selectedQuestions.length === 20,
  'Selector selects exactly 20 questions from the 20 eligible questions in the mixed pool'
);

const poisonSelected = selectedQuestions.filter(q => q.id.includes('POISON'));
assert(
  poisonSelected.length === 0,
  'Zero excluded or unmatched questions were selected (100% strict exclusion verified)'
);

console.log('\n================================================================');
console.log(`TEST SUMMARY: ${passedTests} / ${totalTests} TESTS PASSED`);
console.log('================================================================\n');

if (passedTests === totalTests) {
  console.log('[SUCCESS] ALL FAIL-CLOSED CURRICULUM MATCHER TESTS PASSED PERFECTLY!\n');
  process.exit(0);
} else {
  console.error('[ERROR] Some tests failed.\n');
  process.exit(1);
}
