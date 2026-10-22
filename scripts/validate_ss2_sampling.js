/**
 * SS2 Question Bank & Weighted Sampling Automated Validation Test Suite (Node.js)
 * Standard Height International School - Offline CBT System
 */
const fs = require('fs');
const path = require('path');

// Setup global mock for browser scripts
global.window = global;

// Load dependencies
require('../js/paper_config.js');
require('../js/question_bank_ss2.js');
const selector = require('../js/question_selector.js');

console.log('================================================================');
console.log('SS2 QUESTION BANK & SAMPLING ENGINE AUTOMATED VALIDATION SUITE');
console.log('================================================================\n');

const bank = global.QUESTION_BANK_SS2;
if (!bank) {
  console.error('FATAL: QUESTION_BANK_SS2 not loaded');
  process.exit(1);
}

const subjects = Object.keys(bank);
console.log(`Found ${subjects.length} subjects in SS2 question bank:`);

let allPassed = true;
const summaryTable = [];

subjects.forEach(subjectName => {
  const qs = bank[subjectName];
  const errors = [];
  const warnings = [];

  // 1. Bank count
  if (qs.length < 30) {
    errors.push(`Total questions ${qs.length} < 30`);
  }

  // 2. ID uniqueness & field checks
  const ids = new Set();
  const stems = new Set();
  const optCounts = { A: 0, B: 0, C: 0, D: 0 };
  const diffCounts = { easy: 0, moderate: 0, challenging: 0 };
  const weekCounts = {};

  qs.forEach((q, idx) => {
    if (!q.id || ids.has(q.id)) {
      errors.push(`Duplicate or missing id at index ${idx}: ${q.id}`);
    }
    ids.add(q.id);

    if (q.class !== 'SS2') errors.push(`${q.id}: class must be SS2, got ${q.class}`);
    if (q.subject !== subjectName) errors.push(`${q.id}: subject mismatch`);
    if (q.term !== 'First Term') errors.push(`${q.id}: term mismatch`);

    // Stems
    const norm = q.question_text.toLowerCase().replace(/[^\w\s]/g, '').trim();
    if (stems.has(norm)) {
      errors.push(`${q.id}: duplicate question stem`);
    }
    stems.add(norm);

    // Prohibited phrases
    if (/all of the above/i.test(q.question_text) || /none of the above/i.test(q.question_text)) {
      errors.push(`${q.id}: contains prohibited all/none of the above in stem`);
    }

    // Options
    const optKeys = Object.keys(q.options || {});
    if (optKeys.length !== 4 || !['A', 'B', 'C', 'D'].every(k => optKeys.includes(k))) {
      errors.push(`${q.id}: invalid option keys`);
    } else {
      const vals = Object.values(q.options);
      if (new Set(vals).size !== 4) {
        errors.push(`${q.id}: duplicate option text`);
      }
      vals.forEach(v => {
        if (/all of the above/i.test(v) || /none of the above/i.test(v)) {
          errors.push(`${q.id}: option contains prohibited phrase: ${v}`);
        }
      });
    }

    // Correct option
    if (!['A', 'B', 'C', 'D'].includes(q.correct_option)) {
      errors.push(`${q.id}: invalid correct_option: ${q.correct_option}`);
    } else {
      optCounts[q.correct_option] = (optCounts[q.correct_option] || 0) + 1;
    }

    // Difficulty
    if (!['easy', 'moderate', 'challenging'].includes(q.difficulty)) {
      errors.push(`${q.id}: invalid difficulty: ${q.difficulty}`);
    } else {
      diffCounts[q.difficulty] = (diffCounts[q.difficulty] || 0) + 1;
    }

    // Source week
    weekCounts[q.source_week] = (weekCounts[q.source_week] || 0) + 1;
  });

  // 3. 100-Seed Simulation Test
  const numSeeds = 100;
  const weekAppearances = {};
  Object.keys(weekCounts).forEach(w => { weekAppearances[w] = []; });

  let w10PresentCount = 0;
  let w11PresentCount = 0;
  let w12PresentCount = 0;
  let w13PresentCount = 0;
  const weeksCoveredList = [];
  const maxPerWeekList = [];
  let prevFirstSeedQuestions = null;

  for (let s = 1; s <= numSeeds; s++) {
    const seed = `SHIS/SS2/${String(s).padStart(3, '0')}`;
    const selected = selector.selectSubjectQuestions(qs, seed, 'SS2', 'VALIDATION', subjectName);

    if (selected.length !== 20) {
      errors.push(`Seed ${seed}: selected ${selected.length} questions instead of 20`);
    }

    const selWeeks = {};
    selected.forEach(q => {
      selWeeks[q.source_week] = (selWeeks[q.source_week] || 0) + 1;
    });

    const coveredWeeksCount = Object.keys(selWeeks).length;
    weeksCoveredList.push(coveredWeeksCount);

    const maxInWeek = Math.max(...Object.values(selWeeks));
    maxPerWeekList.push(maxInWeek);
    if (maxInWeek > 4) {
      warnings.push(`Seed ${seed}: exceeded soft max with ${maxInWeek} in one week`);
    }

    Object.keys(weekCounts).forEach(w => {
      weekAppearances[w].push(selWeeks[w] || 0);
    });

    if (selWeeks[10] || selWeeks['10']) w10PresentCount++;
    if (selWeeks[11] || selWeeks['11']) w11PresentCount++;
    if (selWeeks[12] || selWeeks['12']) w12PresentCount++;
    if (selWeeks[13] || selWeeks['13']) w13PresentCount++;

    if (s === 1) {
      prevFirstSeedQuestions = selected.map(q => q.id).join(',');
    }
  }

  // Reproducibility test
  const recheck = selector.selectSubjectQuestions(qs, 'SHIS/SS2/001', 'SS2', 'VALIDATION', subjectName);
  const recheckIds = recheck.map(q => q.id).join(',');
  if (recheckIds !== prevFirstSeedQuestions) {
    errors.push('Reproducibility check failed: identical seed gave different results!');
  }

  // Check that every week has non-zero opportunity
  Object.keys(weekAppearances).forEach(w => {
    const totalApp = weekAppearances[w].reduce((sum, v) => sum + v, 0);
    if (totalApp === 0) {
      errors.push(`Eligible teaching week ${w} had ZERO appearances across 100 seeds!`);
    }
  });

  // Calculate averages per week
  const avgWeekly = {};
  const sortedWeeks = Object.keys(weekAppearances).sort((a, b) => parseInt(a) - parseInt(b));
  sortedWeeks.forEach(w => {
    const sum = weekAppearances[w].reduce((a, b) => a + b, 0);
    avgWeekly[w] = (sum / numSeeds).toFixed(2);
  });

  const minWeeksCovered = Math.min(...weeksCoveredList);
  const avgWeeksCovered = (weeksCoveredList.reduce((a, b) => a + b, 0) / numSeeds).toFixed(1);
  const maxPerWeekOverall = Math.max(...maxPerWeekList);

  const status = errors.length === 0 ? (warnings.length === 0 ? 'PASS' : 'WARN') : 'FAIL';
  if (errors.length > 0) allPassed = false;

  console.log(`[${status}] ${subjectName.padEnd(35)} Bank: ${qs.length} | Opts: A=${optCounts.A} B=${optCounts.B} C=${optCounts.C} D=${optCounts.D} | Min Wks: ${minWeeksCovered} | Max/Wk: ${maxPerWeekOverall}`);
  if (errors.length > 0) {
    errors.forEach(e => console.log(`   ERROR: ${e}`));
  }

  summaryTable.push({
    subject: subjectName,
    status,
    totalQuestions: qs.length,
    optionBalance: optCounts,
    difficulty: diffCounts,
    minWeeksCovered,
    avgWeeksCovered,
    maxPerWeekOverall,
    w10PresencePct: weekCounts[10] ? `${w10PresentCount}%` : 'N/A',
    w11PresencePct: weekCounts[11] ? `${w11PresentCount}%` : 'N/A',
    w12PresencePct: weekCounts[12] ? `${w12PresentCount}%` : 'N/A',
    w13PresencePct: weekCounts[13] ? `${w13PresentCount}%` : 'N/A',
    avgWeekly
  });
});

console.log('\n================================================================');
console.log(`OVERALL SS2 VALIDATION RESULT: ${allPassed ? 'ALL 17 SUBJECTS PASSED PERFECTLY' : 'FAILURES DETECTED'}`);
console.log('================================================================\n');

// Write validation summary JSON
fs.writeFileSync(
  path.join(__dirname, '../data/ss2_validation_summary.json'),
  JSON.stringify(summaryTable, null, 2),
  'utf-8'
);

if (!allPassed) {
  process.exit(1);
}
