/**
 * 1,000-Seed Tertile Probability Distribution Verification Script
 * Standard Height International School - Offline CBT System
 */
global.window = global;
require('../js/paper_config.js');
require('../js/curriculum.js');
require('../js/question_bank_ss1.js');
require('../js/question_bank_ss2.js');
require('../js/question_bank_ss3.js');
const selector = require('../js/question_selector.js');

function analyzeClass(className, bank) {
  console.log(`\n================================================================`);
  console.log(`TERTILE PROBABILITY SAMPLING VERIFICATION: ${className} (1,000 SEEDS / SUBJ)`);
  console.log(`================================================================`);

  let totalEarliest = 0;
  let totalMiddle = 0;
  let totalLatest = 0;
  let totalQuestionsSelected = 0;

  const subjects = Object.keys(bank);
  const numSeeds = 1000;

  subjects.forEach(subjectName => {
    const qs = bank[subjectName];
    // Find unique teaching weeks for this subject
    const uniqueWeeks = Array.from(new Set(qs.map(q => {
      const w = q.source_week;
      if (typeof w === 'number') return w;
      if (typeof w === 'string') {
        if (w.includes('-')) return parseFloat(w.split('-')[0]);
        return parseFloat(w) || 1.0;
      }
      return 1.0;
    }))).sort((a, b) => a - b);

    const n = uniqueWeeks.length;
    // Divide unique weeks into 3 tertiles: earliest, middle, latest
    const tertileSize = n / 3.0;
    const earliestWeeks = new Set(uniqueWeeks.slice(0, Math.round(tertileSize)));
    const latestWeeks = new Set(uniqueWeeks.slice(Math.round(2 * tertileSize)));
    const middleWeeks = new Set(uniqueWeeks.filter(w => !earliestWeeks.has(w) && !latestWeeks.has(w)));

    let subjEarliest = 0;
    let subjMiddle = 0;
    let subjLatest = 0;

    for (let s = 1; s <= numSeeds; s++) {
      const reg = `SHIS/${className}/${String(s).padStart(4, '0')}`;
      const selected = selector.selectSubjectQuestions(qs, reg, className, 'EXAM', subjectName);

      selected.forEach(q => {
        let w = q.source_week;
        if (typeof w === 'string') {
          if (w.includes('-')) w = parseFloat(w.split('-')[0]);
          else w = parseFloat(w) || 1.0;
        }
        if (earliestWeeks.has(w)) subjEarliest++;
        else if (middleWeeks.has(w)) subjMiddle++;
        else subjLatest++;
      });
    }

    const subjTotal = numSeeds * 20;
    totalEarliest += subjEarliest;
    totalMiddle += subjMiddle;
    totalLatest += subjLatest;
    totalQuestionsSelected += subjTotal;

    const ePct = ((subjEarliest / subjTotal) * 100).toFixed(1);
    const mPct = ((subjMiddle / subjTotal) * 100).toFixed(1);
    const lPct = ((subjLatest / subjTotal) * 100).toFixed(1);

    console.log(`  ${subjectName.padEnd(32)} -> Earliest: ${ePct}% | Middle: ${mPct}% | Latest: ${lPct}% (Weeks: ${n})`);
  });

  const overallEarliestPct = ((totalEarliest / totalQuestionsSelected) * 100).toFixed(2);
  const overallMiddlePct = ((totalMiddle / totalQuestionsSelected) * 100).toFixed(2);
  const overallLatestPct = ((totalLatest / totalQuestionsSelected) * 100).toFixed(2);

  console.log(`\n--- ${className} AGGREGATE OBSERVED DISTRIBUTION (Across ${subjects.length * numSeeds} Papers / ${totalQuestionsSelected.toLocaleString()} Questions) ---`);
  console.log(`  Earliest Third : ${overallEarliestPct}%  (Target: ~38%–41%)`);
  console.log(`  Middle Third   : ${overallMiddlePct}%  (Target: ~32%–35%)`);
  console.log(`  Latest Third   : ${overallLatestPct}%  (Target: ~26%–30%)`);

  return {
    class: className,
    earliest: parseFloat(overallEarliestPct),
    middle: parseFloat(overallMiddlePct),
    latest: parseFloat(overallLatestPct)
  };
}

const r1 = analyzeClass('SS1', global.QUESTION_BANK_SS1);
const r2 = analyzeClass('SS2', global.QUESTION_BANK_SS2);
const r3 = analyzeClass('SS3', global.QUESTION_BANK_SS3);

console.log(`\n================================================================`);
console.log(`FINAL SAMPLING SUMMARY ACROSS ALL THREE SENIOR CLASSES`);
console.log(`================================================================`);
[r1, r2, r3].forEach(r => {
  const eOk = r.earliest >= 37.0 && r.earliest <= 42.0;
  const mOk = r.middle >= 31.0 && r.middle <= 36.0;
  const lOk = r.latest >= 25.0 && r.latest <= 31.0;
  const pass = eOk && mOk && lOk;
  console.log(`${r.class}: Earliest=${r.earliest}% (${eOk ? 'PASS' : 'WARN'}), Middle=${r.middle}% (${mOk ? 'PASS' : 'WARN'}), Latest=${r.latest}% (${lOk ? 'PASS' : 'WARN'}) -> ${pass ? 'ALL TARGET BOUNDS SATISFIED' : 'CHECK'}`);
});
