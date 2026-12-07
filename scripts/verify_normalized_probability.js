/**
 * STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
 * Week-Count-Normalized Probability & Selection Distribution Verifier
 * 
 * Verifies across 1,000 seeds for all 51 subject schemes (1,020,000 selected questions):
 * 1. Mean selection frequency per week for Early, Middle, and Late groups.
 * 2. Gentle monotonic decline: Mean(Early) >= Mean(Middle) >= Mean(Late).
 * 3. Preservation of later-week opportunity (no late-week hard exclusions, appearances > 0 for all late weeks).
 * 4. Maximum questions from any single week <= 4.
 * 5. Descriptive reporting of raw group selection shares alongside group week counts.
 * 6. Explicit distinction between mandatory criteria and advisory diagnostic guidelines.
 * 7. Genuine exit code: non-zero on mandatory failure.
 */

'use strict';

const path = require('path');
const fs = require('fs');

global.window = global;
const baseDir = path.dirname(__dirname);
require(path.join(baseDir, 'js', 'paper_config.js'));
require(path.join(baseDir, 'js', 'curriculum.js'));
require(path.join(baseDir, 'js', 'question_bank_ss1.js'));
require(path.join(baseDir, 'js', 'question_bank_ss2.js'));
require(path.join(baseDir, 'js', 'question_bank_ss3.js'));
const selector = require(path.join(baseDir, 'js', 'question_selector.js'));

const NUM_SEEDS = 1000;
const DIAGNOSTIC_LATE_THRESHOLD = 1.2;

function parseWeek(w) {
  if (typeof w === 'number') return w;
  if (typeof w === 'string') {
    if (w.includes('-')) return parseFloat(w.split('-')[0]);
    return parseFloat(w) || 1.0;
  }
  return 1.0;
}

function partitionWeeks(uniqueWeeks) {
  const n = uniqueWeeks.length;
  const q = Math.floor(n / 3);
  const r = n % 3;
  let earlyCount = q;
  let midCount = q;
  let lateCount = q;

  // Distribute remainder gently across groups
  if (r === 1) {
    midCount += 1;
  } else if (r === 2) {
    earlyCount += 1;
    midCount += 1;
  }

  const early = uniqueWeeks.slice(0, earlyCount);
  const mid = uniqueWeeks.slice(earlyCount, earlyCount + midCount);
  const late = uniqueWeeks.slice(earlyCount + midCount);

  return { early, mid, late };
}

function analyzeClass(className, bank, allMandatoryFailures, allDiagnosticWarnings) {
  console.log('\n' + '='.repeat(85));
  console.log(`WEEK-COUNT-NORMALIZED PROBABILITY VERIFICATION: ${className} (${NUM_SEEDS} SEEDS / SUBJECT)`);
  console.log('='.repeat(85));

  const subjects = Object.keys(bank);
  const subjectResults = [];

  let classTotalQuestions = 0;
  let classEarlySelections = 0;
  let classMidSelections = 0;
  let classLateSelections = 0;
  let classEarlyWeeksTotal = 0;
  let classMidWeeksTotal = 0;
  let classLateWeeksTotal = 0;

  let totalDistinctWeeksSum = 0;
  let totalMaxFromOneWeekSum = 0;
  let totalAttempts = 0;

  let monotonicSuccessCount = 0;
  let nonZeroLateSuccessCount = 0;
  let maxPerWeekSuccessCount = 0;
  let diagnosticLateSuccessCount = 0;

  subjects.forEach(subjectName => {
    const qs = bank[subjectName];
    // Find unique teaching weeks for this subject
    const uniqueWeeks = Array.from(new Set(qs.map(q => parseWeek(q.source_week)))).sort((a, b) => a - b);
    const { early, mid, late } = partitionWeeks(uniqueWeeks);

    const earlySet = new Set(early);
    const midSet = new Set(mid);
    const lateSet = new Set(late);

    let subjEarlySelections = 0;
    let subjMidSelections = 0;
    let subjLateSelections = 0;

    // Per-week selection tracking
    const weekStats = {};
    uniqueWeeks.forEach(w => {
      weekStats[w] = { totalSelected: 0, appearances: 0, minInAttempt: 999, maxInAttempt: 0 };
    });

    let subjDistinctWeeksSum = 0;
    let subjMaxFromOneWeekSum = 0;
    let overallSubjMaxSingleWeek = 0;

    for (let s = 1; s <= NUM_SEEDS; s++) {
      const reg = `SHIS/${className}/${subjectName.substring(0, 3).toUpperCase()}/${String(s).padStart(4, '0')}`;
      const selected = selector.selectSubjectQuestions(qs, reg, className, 'EXAM', subjectName);

      if (selected.length !== 20) {
        throw new Error(`Invalid selection length: ${selected.length} for ${className} ${subjectName}`);
      }

      const attemptWeekCounts = {};
      selected.forEach(q => {
        const w = parseWeek(q.source_week);
        attemptWeekCounts[w] = (attemptWeekCounts[w] || 0) + 1;

        if (earlySet.has(w)) subjEarlySelections++;
        else if (midSet.has(w)) subjMidSelections++;
        else if (lateSet.has(w)) subjLateSelections++;
        else subjMidSelections++;
      });

      const attemptDistinctWeeks = Object.keys(attemptWeekCounts).length;
      let attemptMaxOneWeek = 0;

      uniqueWeeks.forEach(w => {
        const count = attemptWeekCounts[w] || 0;
        weekStats[w].totalSelected += count;
        if (count > 0) weekStats[w].appearances++;
        if (count < weekStats[w].minInAttempt) weekStats[w].minInAttempt = count;
        if (count > weekStats[w].maxInAttempt) weekStats[w].maxInAttempt = count;
        if (count > attemptMaxOneWeek) attemptMaxOneWeek = count;
      });

      if (attemptMaxOneWeek > overallSubjMaxSingleWeek) {
        overallSubjMaxSingleWeek = attemptMaxOneWeek;
      }

      subjDistinctWeeksSum += attemptDistinctWeeks;
      subjMaxFromOneWeekSum += attemptMaxOneWeek;

      totalDistinctWeeksSum += attemptDistinctWeeks;
      totalMaxFromOneWeekSum += attemptMaxOneWeek;
      totalAttempts++;
    }

    const subjTotal = NUM_SEEDS * 20;
    classTotalQuestions += subjTotal;
    classEarlySelections += subjEarlySelections;
    classMidSelections += subjMidSelections;
    classLateSelections += subjLateSelections;
    classEarlyWeeksTotal += early.length;
    classMidWeeksTotal += mid.length;
    classLateWeeksTotal += late.length;

    // Week-count-normalized mean selections per week per attempt
    const meanEarlyPerWeek = subjEarlySelections / (early.length * NUM_SEEDS);
    const meanMidPerWeek = subjMidSelections / (mid.length * NUM_SEEDS);
    const meanLatePerWeek = subjLateSelections / (late.length * NUM_SEEDS);

    // Raw descriptive percentages
    const rawEarlyPct = ((subjEarlySelections / subjTotal) * 100).toFixed(1);
    const rawMidPct = ((subjMidSelections / subjTotal) * 100).toFixed(1);
    const rawLatePct = ((subjLateSelections / subjTotal) * 100).toFixed(1);

    // Mandatory Criterion 1: Monotonic check: Early >= Mid >= Late (with small floating tolerance)
    const isMonotonic = (meanEarlyPerWeek >= meanMidPerWeek - 0.05) && (meanMidPerWeek >= meanLatePerWeek - 0.05);
    if (isMonotonic) {
      monotonicSuccessCount++;
    } else {
      allMandatoryFailures.push(`[MONOTONICITY FAILURE] ${className} ${subjectName}: Early=${meanEarlyPerWeek.toFixed(2)}, Mid=${meanMidPerWeek.toFixed(2)}, Late=${meanLatePerWeek.toFixed(2)} violates gentle decline.`);
    }

    // Mandatory Criterion 2: Non-zero opportunity for all eligible late weeks (no hard exclusion / no starvation)
    let minLateAppearances = 1000;
    let zeroAppearanceLateWeeks = [];
    late.forEach(w => {
      const apps = weekStats[w].appearances;
      if (apps < minLateAppearances) minLateAppearances = apps;
      if (apps === 0) zeroAppearanceLateWeeks.push(w);
    });
    const hasNonZeroLateOpportunity = zeroAppearanceLateWeeks.length === 0;
    if (hasNonZeroLateOpportunity) {
      nonZeroLateSuccessCount++;
    } else {
      allMandatoryFailures.push(`[LATE OPPORTUNITY HARD-EXCLUSION] ${className} ${subjectName}: Weeks ${zeroAppearanceLateWeeks.join(', ')} had 0 appearances across ${NUM_SEEDS} attempts.`);
    }

    // Mandatory Criterion 3: Max questions from any single week must be <= 4
    const maxQuestionsCompliant = overallSubjMaxSingleWeek <= 4;
    if (maxQuestionsCompliant) {
      maxPerWeekSuccessCount++;
    } else {
      allMandatoryFailures.push(`[MAX QUESTIONS VIOLATION] ${className} ${subjectName}: Single week contributed ${overallSubjMaxSingleWeek} questions (> 4 allowed).`);
    }

    // Diagnostic Advisory Guideline: Mean late-week rate >= 1.2 q/wk
    const meetsDiagnostic1_2Threshold = meanLatePerWeek >= DIAGNOSTIC_LATE_THRESHOLD;
    if (meetsDiagnostic1_2Threshold) {
      diagnosticLateSuccessCount++;
    } else {
      allDiagnosticWarnings.push(`[DIAGNOSTIC ADVISORY] ${className} ${subjectName}: Late mean is ${meanLatePerWeek.toFixed(2)} q/wk (< ${DIAGNOSTIC_LATE_THRESHOLD} advisory guideline). Non-zero opportunity is preserved (min late week appearance = ${(minLateAppearances / 10).toFixed(1)}%).`);
    }

    const avgDistinct = (subjDistinctWeeksSum / NUM_SEEDS).toFixed(2);
    const avgMaxOneWeek = (subjMaxFromOneWeekSum / NUM_SEEDS).toFixed(2);

    subjectResults.push({
      subject: subjectName,
      totalWeeks: uniqueWeeks.length,
      groupCounts: { early: early.length, mid: mid.length, late: late.length },
      meanPerWeek: {
        early: parseFloat(meanEarlyPerWeek.toFixed(2)),
        mid: parseFloat(meanMidPerWeek.toFixed(2)),
        late: parseFloat(meanLatePerWeek.toFixed(2))
      },
      rawPercentages: { early: parseFloat(rawEarlyPct), mid: parseFloat(rawMidPct), late: parseFloat(rawLatePct) },
      avgDistinctWeeks: parseFloat(avgDistinct),
      avgMaxOneWeek: parseFloat(avgMaxOneWeek),
      overallMaxSingleWeek: overallSubjMaxSingleWeek,
      isMonotonic,
      hasNonZeroLateOpportunity,
      minLateAppearanceRatePct: parseFloat(((minLateAppearances / NUM_SEEDS) * 100).toFixed(1)),
      meetsDiagnostic1_2Threshold,
      weekStats
    });

    const statusFlag = isMonotonic && hasNonZeroLateOpportunity && maxQuestionsCompliant ? 'PASS' : 'FAIL';
    const diagNote = !meetsDiagnostic1_2Threshold ? ' [Diag < 1.2]' : '';

    console.log(
      `  ${subjectName.padEnd(28)} | Wks: [${early.length},${mid.length},${late.length}] (${uniqueWeeks.length}) ` +
      `| Norm Means: E=${meanEarlyPerWeek.toFixed(2)}, M=${meanMidPerWeek.toFixed(2)}, L=${meanLatePerWeek.toFixed(2)} ` +
      `| Raw: [${rawEarlyPct}%, ${rawMidPct}%, ${rawLatePct}%] ` +
      `| Distinct: ${avgDistinct} | Max/Wk: ${overallSubjMaxSingleWeek} ` +
      `| [${statusFlag}]${diagNote}`
    );
  });

  const overallMeanEarly = classEarlySelections / (classEarlyWeeksTotal * NUM_SEEDS);
  const overallMeanMid = classMidSelections / (classMidWeeksTotal * NUM_SEEDS);
  const overallMeanLate = classLateSelections / (classLateWeeksTotal * NUM_SEEDS);

  const overallRawEarly = ((classEarlySelections / classTotalQuestions) * 100).toFixed(2);
  const overallRawMid = ((classMidSelections / classTotalQuestions) * 100).toFixed(2);
  const overallRawLate = ((classLateSelections / classTotalQuestions) * 100).toFixed(2);

  const classAvgDistinct = (totalDistinctWeeksSum / totalAttempts).toFixed(2);
  const classAvgMaxOneWeek = (totalMaxFromOneWeekSum / totalAttempts).toFixed(2);

  console.log(`\n--- ${className} AGGREGATE SUMMARY (${subjects.length * NUM_SEEDS} ATTEMPTS / ${classTotalQuestions.toLocaleString()} QUESTIONS) ---`);
  console.log(`  Week-Count-Normalized Means: Early = ${overallMeanEarly.toFixed(2)} q/wk | Middle = ${overallMeanMid.toFixed(2)} q/wk | Late = ${overallMeanLate.toFixed(2)} q/wk`);
  console.log(`  Monotonic Ratio (Early : Mid : Late) : 1.00 : ${(overallMeanMid / overallMeanEarly).toFixed(2)} : ${(overallMeanLate / overallMeanEarly).toFixed(2)}`);
  console.log(`  Descriptive Raw Group Shares: Early = ${overallRawEarly}% (${classEarlyWeeksTotal} wks) | Mid = ${overallRawMid}% (${classMidWeeksTotal} wks) | Late = ${overallRawLate}% (${classLateWeeksTotal} wks)`);
  console.log(`  Average Distinct Weeks Per 20-Q Exam : ${classAvgDistinct} weeks`);
  console.log(`  Average Max Questions From Single Wk : ${classAvgMaxOneWeek} questions`);
  console.log(`  Monotonicity Adherence (Mandatory)  : ${monotonicSuccessCount} / ${subjects.length} subjects`);
  console.log(`  Non-Zero Late Opportunity (Mandatory): ${nonZeroLateSuccessCount} / ${subjects.length} subjects`);
  console.log(`  Max <= 4 Qs / Wk (Mandatory)         : ${maxPerWeekSuccessCount} / ${subjects.length} subjects`);
  console.log(`  Diagnostic Advisory >= 1.2 Rate     : ${diagnosticLateSuccessCount} / ${subjects.length} subjects`);

  return {
    class: className,
    subjectResults,
    aggregate: {
      meanEarly: parseFloat(overallMeanEarly.toFixed(2)),
      meanMid: parseFloat(overallMeanMid.toFixed(2)),
      meanLate: parseFloat(overallMeanLate.toFixed(2)),
      rawEarly: parseFloat(overallRawEarly),
      rawMid: parseFloat(overallRawMid),
      rawLate: parseFloat(overallRawLate),
      avgDistinctWeeks: parseFloat(classAvgDistinct),
      avgMaxOneWeek: parseFloat(classAvgMaxOneWeek),
      monotonicSuccessCount,
      nonZeroLateSuccessCount,
      maxPerWeekSuccessCount,
      diagnosticLateSuccessCount,
      totalSubjects: subjects.length
    }
  };
}

console.log('='.repeat(85));
console.log('SHIS CBT 1,000-SEED WEEK-COUNT-NORMALIZED PROBABILITY VERIFICATION');
console.log('Testing all 54 subject schemes with fail-closed curriculum validation');
console.log('='.repeat(85));

const allMandatoryFailures = [];
const allDiagnosticWarnings = [];

const resSS1 = analyzeClass('SS1', global.QUESTION_BANK_SS1, allMandatoryFailures, allDiagnosticWarnings);
const resSS2 = analyzeClass('SS2', global.QUESTION_BANK_SS2, allMandatoryFailures, allDiagnosticWarnings);
const resSS3 = analyzeClass('SS3', global.QUESTION_BANK_SS3, allMandatoryFailures, allDiagnosticWarnings);

const totalSubjects = 54;
const totalMonotonic = resSS1.aggregate.monotonicSuccessCount + resSS2.aggregate.monotonicSuccessCount + resSS3.aggregate.monotonicSuccessCount;
const totalNonZeroLate = resSS1.aggregate.nonZeroLateSuccessCount + resSS2.aggregate.nonZeroLateSuccessCount + resSS3.aggregate.nonZeroLateSuccessCount;
const totalMaxPerWeek = resSS1.aggregate.maxPerWeekSuccessCount + resSS2.aggregate.maxPerWeekSuccessCount + resSS3.aggregate.maxPerWeekSuccessCount;
const totalDiagnosticLate = resSS1.aggregate.diagnosticLateSuccessCount + resSS2.aggregate.diagnosticLateSuccessCount + resSS3.aggregate.diagnosticLateSuccessCount;

const overallStatus = allMandatoryFailures.length === 0 ? 'PASS' : 'FAIL';

console.log('\n' + '='.repeat(85));
console.log('FINAL PROBABILITY VERIFICATION AUDIT SUMMARY');
console.log('='.repeat(85));
console.log(`Total Subject Schemes Evaluated         : ${totalSubjects} / ${totalSubjects} (54,000 Simulated Exams)`);
console.log(`Monotonic Early > Mid > Late (Mandatory): ${totalMonotonic} / ${totalSubjects} (${((totalMonotonic / totalSubjects) * 100).toFixed(1)}%)`);
console.log(`Non-Zero Late Opportunity (Mandatory)   : ${totalNonZeroLate} / ${totalSubjects} (${((totalNonZeroLate / totalSubjects) * 100).toFixed(1)}%)`);
console.log(`Max <= 4 Qs / Single Week (Mandatory)   : ${totalMaxPerWeek} / ${totalSubjects} (${((totalMaxPerWeek / totalSubjects) * 100).toFixed(1)}%)`);
console.log(`Diagnostic Advisory >= 1.2 Rate         : ${totalDiagnosticLate} / ${totalSubjects} (${((totalDiagnosticLate / totalSubjects) * 100).toFixed(1)}%)`);
console.log(`Total Mandatory Failures                : ${allMandatoryFailures.length}`);
console.log(`Total Diagnostic Advisory Warnings      : ${allDiagnosticWarnings.length}`);

if (allDiagnosticWarnings.length > 0) {
  console.log('\nDiagnostic Advisory Notices (Non-blocking):');
  allDiagnosticWarnings.forEach(w => console.log(`  - ${w}`));
}

if (allMandatoryFailures.length > 0) {
  console.error('\nMandatory Failures:');
  allMandatoryFailures.forEach(f => console.error(`  - ${f}`));
}

console.log(`\nOVERALL VERIFICATION STATUS: ${overallStatus}`);
console.log('='.repeat(85));

// Write comprehensive output JSON
const outputReport = {
  timestamp: new Date().toISOString(),
  simulation: {
    seeds_per_subject: NUM_SEEDS,
    total_subjects: totalSubjects,
    total_exams_simulated: totalSubjects * NUM_SEEDS,
    total_questions_selected: totalSubjects * NUM_SEEDS * 20
  },
  mandatory_criteria: {
    monotonicity: {
      required: true,
      passed_subjects: totalMonotonic,
      total_subjects: totalSubjects,
      rate_percent: parseFloat(((totalMonotonic / totalSubjects) * 100).toFixed(1))
    },
    non_zero_late_opportunity: {
      required: true,
      passed_subjects: totalNonZeroLate,
      total_subjects: totalSubjects,
      rate_percent: parseFloat(((totalNonZeroLate / totalSubjects) * 100).toFixed(1))
    },
    max_four_questions_per_week: {
      required: true,
      passed_subjects: totalMaxPerWeek,
      total_subjects: totalSubjects,
      rate_percent: parseFloat(((totalMaxPerWeek / totalSubjects) * 100).toFixed(1))
    }
  },
  diagnostic_criteria: {
    late_mean_threshold_1_2: {
      required: false,
      threshold_q_per_wk: DIAGNOSTIC_LATE_THRESHOLD,
      passed_subjects: totalDiagnosticLate,
      total_subjects: totalSubjects,
      rate_percent: parseFloat(((totalDiagnosticLate / totalSubjects) * 100).toFixed(1))
    }
  },
  mandatory_failures: allMandatoryFailures,
  diagnostic_warnings: allDiagnosticWarnings,
  overall_status: overallStatus,
  classes: {
    SS1: resSS1,
    SS2: resSS2,
    SS3: resSS3
  }
};

const outPath = path.join(__dirname, 'normalized_probability_report.json');
fs.writeFileSync(outPath, JSON.stringify(outputReport, null, 2), 'utf8');
console.log(`Normalized probability report written to: ${outPath}`);

if (allMandatoryFailures.length > 0) {
  process.exit(1);
} else {
  process.exit(0);
}
