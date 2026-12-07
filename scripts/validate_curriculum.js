/**
 * STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
 * JavaScript Foundation Validator (Runs in Node.js or Browser)
 */

(function () {
  'use strict';

  const isNode = typeof module !== 'undefined' && module.exports;

  let curriculum, papers, questionBank, selector;

  if (isNode) {
    const path = require('path');
    const baseDir = path.dirname(__dirname);
    global.window = global;
    require(path.join(baseDir, 'js', 'curriculum.js'));
    curriculum = global.window.CBT_CURRICULUM;
    papers = require(path.join(baseDir, 'js', 'paper_config.js'));
    global.window.CBT_PAPERS = papers;
    require(path.join(baseDir, 'js', 'question_bank_ss1.js'));
    questionBank = require(path.join(baseDir, 'js', 'question_bank_schema.js'));
    global.window.CBT_QUESTION_BANK = questionBank;
    selector = require(path.join(baseDir, 'js', 'question_selector.js'));
    global.window.CBT_QUESTION_SELECTOR = selector;
  } else {
    curriculum = window.CBT_CURRICULUM;
    papers = window.CBT_PAPERS;
    questionBank = window.CBT_QUESTION_BANK;
    selector = window.CBT_QUESTION_SELECTOR;
  }

  console.log('='.repeat(70));
  console.log('SHIS CBT JAVASCRIPT ARCHITECTURE VALIDATION');
  console.log('='.repeat(70));

  let passed = 0;
  let failed = 0;

  function assert(condition, testName) {
    if (condition) {
      console.log(`[PASS] ${testName}`);
      passed++;
    } else {
      console.error(`[FAIL] ${testName}`);
      failed++;
    }
  }

  // 1. Curriculum Data Validation
  let expectedTeachable = 435;
  let expectedExcluded = 220;
  let expectedTotal = 655;

  if (isNode) {
    try {
      const fs = require('fs');
      const repPath = path.join(baseDir, 'data', 'extraction_report.json');
      if (fs.existsSync(repPath)) {
        const extractionReport = JSON.parse(fs.readFileSync(repPath, 'utf8'));
        if (extractionReport && extractionReport.overall_summary) {
          expectedTotal = extractionReport.overall_summary.total_weeks_extracted || expectedTotal;
          expectedTeachable = extractionReport.overall_summary.total_teaching_weeks || expectedTeachable;
          expectedExcluded = extractionReport.overall_summary.total_excluded_weeks || expectedExcluded;
        }
      }
    } catch (e) {
      // Use standard authoritative baseline if extraction report is unavailable
    }
  }

  assert(Array.isArray(curriculum), 'Curriculum is an array');
  assert(curriculum.length === expectedTotal, `Curriculum contains expected ${expectedTotal} records (found: ${curriculum.length})`);

  const teachableWeeks = curriculum.filter(r => r.has_teachable_content);
  const excludedWeeks = curriculum.filter(r => !r.has_teachable_content);
  assert(teachableWeeks.length === expectedTeachable, `Teachable weeks count is ${expectedTeachable} (found: ${teachableWeeks.length})`);
  assert(excludedWeeks.length === expectedExcluded, `Excluded weeks count is ${expectedExcluded} (found: ${excludedWeeks.length})`);

  // Check required fields
  const sample = curriculum[0];
  const requiredFields = ['class', 'subject', 'term', 'week_number', 'main_topic', 'subtopics', 'original_wording', 'has_teachable_content'];
  const hasAllFields = requiredFields.every(f => sample.hasOwnProperty(f));
  assert(hasAllFields, `Curriculum record contains all required fields: ${requiredFields.join(', ')}`);

  // 2. Paper Configurations
  assert(papers && papers.PAPER_COMBINATIONS, 'Paper combinations configuration loaded');
  const depts = Object.keys(papers.PAPER_COMBINATIONS);
  assert(depts.includes('SCIENCE') && depts.includes('COMMERCIAL') && depts.includes('ARTS'), 'All 3 departments (SCIENCE, COMMERCIAL, ARTS) configured');

  ['SCIENCE', 'COMMERCIAL', 'ARTS'].forEach(dept => {
    const deptPapers = papers.PAPER_COMBINATIONS[dept];
    assert(deptPapers.length === 5, `${dept} contains exactly 5 examination papers`);
    
    // Check Paper 4 is General Mathematics + Digital Technologies
    const p4 = deptPapers.find(p => p.paperNumber === 4);
    assert(p4 && p4.subjects.includes('General Mathematics') && p4.subjects.includes('Digital Technologies'),
      `${dept} Paper 4 is General Mathematics + Digital Technologies (Shared Group)`);

    // Check Paper 5 is Diction (Oral English)
    const p5 = deptPapers.find(p => p.paperNumber === 5);
    assert(p5 && p5.subjects.includes('Diction (Oral English)') && p5.sharedGroupKey === 'SHARED_DICTION',
      `${dept} Paper 5 is Diction (Oral English) (Shared Group)`);
  });

  // 3. Question Bank Schema & Seed Validation
  assert(questionBank && questionBank.SEED_QUESTIONS, 'Question bank seed questions loaded');
  assert(questionBank.SEED_QUESTIONS.length >= 17, `Question bank has seed questions covering subjects (found: ${questionBank.SEED_QUESTIONS.length})`);

  let seedSchemaValid = true;
  questionBank.SEED_QUESTIONS.forEach(q => {
    const val = questionBank.validateQuestion(q);
    if (!val.isValid) {
      seedSchemaValid = false;
      console.error(`Invalid seed question ${q.id}:`, val.errors);
    }
  });
  assert(seedSchemaValid, 'All seed questions conform 100% to Question Bank Schema');

  // 4. Seeded Question Selector Engine
  const testBank = (typeof window !== 'undefined' && window.QUESTION_BANK_SS1) || questionBank.SEED_QUESTIONS;
  const testSelection1 = selector.selectPaperQuestions({
    department: 'SCIENCE',
    paperNumber: 1,
    class: 'SS1',
    seed: 'TEST_STUDENT_001',
    questionBank: testBank
  });

  const testSelection2 = selector.selectPaperQuestions({
    department: 'SCIENCE',
    paperNumber: 1,
    class: 'SS1',
    seed: 'TEST_STUDENT_001',
    questionBank: testBank
  });

  const testSelectionDiffSeed = selector.selectPaperQuestions({
    department: 'SCIENCE',
    paperNumber: 1,
    class: 'SS1',
    seed: 'TEST_STUDENT_002',
    questionBank: testBank
  });

  assert(testSelection1.totalQuestions === 60, `Selection engine selects exactly 60 questions (found: ${testSelection1.totalQuestions})`);
  assert(testSelection1.sections.length === 3, 'Selection engine creates 3 subject sections for Science Paper 1');

  // Check section quota
  let quotasMet = true;
  testSelection1.sections.forEach(sec => {
    if (sec.questions.length !== 20) quotasMet = false;
  });
  assert(quotasMet, 'Every subject section contains exactly 20 selected questions');

  // Check determinism (same seed => identical question IDs in order)
  const ids1 = testSelection1.sections.flatMap(s => s.questions.map(q => q.id)).join(',');
  const ids2 = testSelection2.sections.flatMap(s => s.questions.map(q => q.id)).join(',');
  assert(ids1 === ids2, 'Identical seed reproduces identical question selection (Deterministic PRNG)');

  // Check seed variation (different seed => different question selection)
  const idsDiff = testSelectionDiffSeed.sections.flatMap(s => s.questions.map(q => q.id)).join(',');
  assert(ids1 !== idsDiff, 'Different seeds produce randomized variations between candidates');

  console.log('='.repeat(70));
  console.log(`VALIDATION SUMMARY: ${passed} PASSED, ${failed} FAILED`);
  console.log('='.repeat(70));

  if (isNode && failed > 0) {
    process.exit(1);
  }
})();
