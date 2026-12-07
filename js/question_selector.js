/**
 * STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
 * Seeded Question Selection Engine
 *
 * Implements mathematical weighted random sampling without replacement:
 * - Position-based linear weighting: weight(i) = 1.15 - 0.30 * ((i - 1) / (n - 1))
 * - Non-linear gamma scaling: weekWeight = Math.pow(linearWeight, 2.5)
 * - Deterministic variation: finalWeight = weekWeight * (0.95 + seededRandom * 0.10)
 * - Seed: registration number + class + paper group + subject + question ID
 * - Exactly 20 questions per subject selected at examination start
 * - Soft max 4 questions per week; covers at least 5 distinct weeks
 * - 100% offline, zero-dependency, reproducible across reloads
 */
(function (global) {
  'use strict';

  /**
   * Parse source week value to numeric float
   */
  function getWeekNum(w) {
    if (typeof w === 'number') return w;
    if (typeof w === 'string') {
      if (w.includes('-')) {
        const parts = w.split('-');
        const n = parseFloat(parts[0]);
        return isNaN(n) ? 1.0 : n;
      }
      const n = parseFloat(w);
      return isNaN(n) ? 1.0 : n;
    }
    return 1.0;
  }

  /**
   * Deterministic 32-bit FNV-1a hash to float in [0, 1)
   */
  function hashSeedToFloat(seedStr) {
    let hash = 2166136261 >>> 0;
    for (let i = 0; i < seedStr.length; i++) {
      hash ^= seedStr.charCodeAt(i);
      hash = Math.imul(hash, 16777619) >>> 0;
    }
    return hash / 4294967296.0;
  }

  /**
   * Mulberry32 32-bit PRNG
   */
  function createPRNG(seedStr) {
    let s = 0;
    for (let i = 0; i < seedStr.length; i++) {
      s = (Math.imul(31, s) + seedStr.charCodeAt(i)) | 0;
    }
    if (s === 0) s = 1337;

    return function nextFloat() {
      s = (s + 0x6D2B79F5) | 0;
      let t = Math.imul(s ^ (s >>> 15), 1 | s);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return (((t ^ (t >>> 14)) >>> 0) / 4294967296.0);
    };
  }

  /**
   * Documented subject aliases for curriculum record normalization
   */
  const SUBJECT_ALIASES = {
    'Financial Accounting/Accounting': 'Financial Accounting',
    'Accounting': 'Financial Accounting',
    'Agricultural Science/Agriculture': 'Agricultural Science',
    'Agriculture': 'Agricultural Science',
    'General Mathematics/Mathematics': 'General Mathematics',
    'Mathematics': 'General Mathematics',
    'Further Mathematics/Further Maths': 'Further Mathematics',
    'Literature in English/Literature': 'Literature in English',
    'Christian Religious Studies/CRS': 'Christian Religious Studies',
    'Citizenship and Heritage Studies/Citizenship': 'Citizenship and Heritage Studies',
    'Digital Technologies/Computer Studies': 'Digital Technologies',
    'Diction': 'Diction (Oral English)',
    'Oral English': 'Diction (Oral English)',
    'Diction/Oral English': 'Diction (Oral English)'
  };

  /**
   * Normalizes subject name using canonical mappings
   */
  function normalizeSubject(s) {
    if (!s || typeof s !== 'string') return '';
    const trimmed = s.trim();
    return SUBJECT_ALIASES[trimmed] || trimmed;
  }

  /**
   * Parses source_week (number, string, or range like '1-2', 'Weeks 7–8') into inclusive span
   */
  function parseWeekSpan(w) {
    if (typeof w === 'number') {
      return { start: w, end: w, isValid: !isNaN(w) };
    }
    if (typeof w === 'string') {
      const cleaned = w.trim().replace(/^Weeks?\s*/i, '').replace(/[\u2013\u2014]/g, '-');
      if (cleaned.includes('-')) {
        const parts = cleaned.split('-');
        const s = parseFloat(parts[0]);
        const e = parseFloat(parts[1]);
        if (!isNaN(s) && !isNaN(e)) {
          return { start: Math.min(s, e), end: Math.max(s, e), isValid: true };
        }
      }
      const n = parseFloat(cleaned);
      if (!isNaN(n)) {
        return { start: n, end: n, isValid: true };
      }
    }
    return { start: NaN, end: NaN, isValid: false };
  }

  /**
   * Finds the single authoritative curriculum record matching class, subject, and week range
   * Matches inclusively against week_start and week_end.
   */
  function matchCurriculumRecord(curriculumRecords, studentClass, subjectName, sourceWeek) {
    if (!Array.isArray(curriculumRecords) || curriculumRecords.length === 0) {
      return { matched: false, reason: 'Curriculum database is empty or not loaded', record: null };
    }
    if (!studentClass || !subjectName) {
      return { matched: false, reason: 'Missing studentClass or subjectName parameters', record: null };
    }

    const normTargetSubj = normalizeSubject(subjectName);
    const span = parseWeekSpan(sourceWeek);
    if (!span.isValid) {
      return { matched: false, reason: `Invalid source week specification: '${sourceWeek}'`, record: null };
    }

    for (let i = 0; i < curriculumRecords.length; i++) {
      const r = curriculumRecords[i];
      if (r.class !== studentClass) continue;
      if (normalizeSubject(r.subject) !== normTargetSubj) continue;

      let rStart = r.week_start;
      let rEnd = r.week_end;
      if (typeof rStart !== 'number' || typeof rEnd !== 'number') {
        const rSpan = parseWeekSpan(r.week_number || r.week_display);
        rStart = rSpan.start;
        rEnd = rSpan.end;
      }

      // Inclusive boundary match: question week span must be contained within curriculum record span
      if (rStart <= span.start && rEnd >= span.end) {
        const isTeachable = r.has_teachable_content === true;
        return {
          matched: true,
          record: r,
          hasTeachableContent: isTeachable,
          reason: isTeachable ? 'Teachable content' : (r.status_note || 'Excluded non-instructional week')
        };
      }
    }

    return {
      matched: false,
      reason: `No curriculum record found for ${studentClass} ${subjectName} covering week ${sourceWeek}`,
      record: null
    };
  }

  /**
   * Validates whether a single question is eligible for selection:
   * STRICT FAIL-CLOSED: Must find a curriculum record AND has_teachable_content === true.
   */
  function isQuestionEligible(question, curriculumRecords, studentClass, subjectName) {
    if (!question) return false;
    const qClass = question.class || studentClass;
    const qSubj = question.subject || subjectName;
    const qWeek = question.source_week;

    const res = matchCurriculumRecord(curriculumRecords, qClass, qSubj, qWeek);
    return res.matched === true && res.hasTeachableContent === true;
  }

  /**
   * Filters question pool by curriculum eligibility with strict fail-closed enforcement.
   * Throws configuration error if fewer than 20 questions remain. NEVER falls back to unfiltered pool.
   */
  function filterEligibleQuestions(questions, studentClass, subjectName, curriculumRecords) {
    const curr = curriculumRecords || global.CBT_CURRICULUM;
    if (!Array.isArray(curr) || curr.length === 0) {
      throw new Error(`Configuration Error: Curriculum database (CBT_CURRICULUM) is required but not loaded for ${studentClass} ${subjectName}.`);
    }

    const eligible = questions.filter(q => isQuestionEligible(q, curr, studentClass, subjectName));

    if (eligible.length < 20) {
      throw new Error(`Configuration Error: Insufficient valid teachable questions for ${studentClass} ${subjectName}: only ${eligible.length} valid questions available (< 20 required). Never falling back to unfiltered pool.`);
    }

    return eligible;
  }

  /**
   * Selects exactly 20 questions for a given subject using weighted sampling
   */
  function selectSubjectQuestions(questions, regNumber, studentClass, paperGroup, subjectName) {
    if (!questions || !Array.isArray(questions)) {
      throw new Error(`Invalid question pool provided for ${studentClass} ${subjectName}`);
    }

    // 1. Strict fail-closed filtering: excludes non-teachable or unmatched questions.
    // Throws clear error if < 20 eligible; NEVER falls back to unfiltered pool.
    const eligibleQuestions = filterEligibleQuestions(questions, studentClass, subjectName, global.CBT_CURRICULUM);

    // 2. Order unique eligible teaching weeks from earliest to latest
    const uniqueWeeks = Array.from(new Set(eligibleQuestions.map(q => getWeekNum(q.source_week)))).sort((a, b) => a - b);
    const n = uniqueWeeks.length;

    // 2. Calculate week position weights:
    // weight(i) = 1.15 - 0.30 * ((i - 1) / (n - 1))
    // Effective sampling weight uses gamma exponent to maintain target aggregate distribution under sampling without replacement
    const weekWeights = {};
    uniqueWeeks.forEach((w, idx) => {
      const pos = idx + 1; // 1-indexed
      const linearW = n > 1 ? (1.15 - 0.30 * ((pos - 1) / (n - 1))) : 1.0;
      weekWeights[w] = Math.pow(linearW, 2.5);
    });

    // 3. Prepare candidate question pool with deterministic variation
    const pool = eligibleQuestions.map(q => {
      const wVal = getWeekNum(q.source_week);
      const baseWeight = weekWeights[wVal] || 1.0;

      const qSeed = `${regNumber}_${studentClass}_${paperGroup}_${subjectName}_${q.id}`;
      const rndVar = hashSeedToFloat(qSeed);
      const finalWeight = baseWeight * (0.95 + rndVar * 0.10);

      return {
        question: q,
        weight: finalWeight,
        week: wVal
      };
    });

    // 2. PRNG for sequential selection
    const sampleSeed = `SAMPLE_${regNumber}_${studentClass}_${paperGroup}_${subjectName}`;
    const prng = createPRNG(sampleSeed);

    const targetCount = 20;
    const selected = [];
    const weekCounts = {};
    let available = pool.slice();

    while (selected.length < targetCount && available.length > 0) {
      // Soft max of 4 per week
      let candidates = available.filter(item => (weekCounts[item.week] || 0) < 4);

      // Relax soft max if candidates cannot satisfy remaining target
      if (selected.length + candidates.length < targetCount) {
        candidates = available.slice();
      }

      // Sum candidate weights
      const totalW = candidates.reduce((sum, item) => sum + item.weight, 0);
      if (totalW <= 0) break;

      // Draw random threshold
      const r = prng() * totalW;
      let acc = 0;
      let chosenIdx = -1;

      for (let i = 0; i < candidates.length; i++) {
        acc += candidates[i].weight;
        if (acc >= r || i === candidates.length - 1) {
          chosenIdx = i;
          break;
        }
      }

      const chosen = candidates[chosenIdx];
      selected.push(chosen.question);
      weekCounts[chosen.week] = (weekCounts[chosen.week] || 0) + 1;

      // Remove selected from available pool
      available = available.filter(item => item.question.id !== chosen.question.id);
    }

    return selected;
  }

  /**
   * Primary entry point: selects questions for an entire multi-subject paper
   */
  function selectPaperQuestions(options) {
    const {
      department,
      paperNumber,
      class: studentClass,
      seed = 'SHIS/DEFAULT/001',
      questionBank = (studentClass === 'SS3' ? (global.QUESTION_BANK_SS3 || {}) : (studentClass === 'SS2' ? (global.QUESTION_BANK_SS2 || {}) : (global.QUESTION_BANK_SS1 || {}))),
      shuffleQuestions = false,
      shuffleOptions = false
    } = options;

    if (!global.CBT_PAPERS) {
      throw new Error('Paper configuration (CBT_PAPERS) is not loaded.');
    }

    const paper = global.CBT_PAPERS.getPaper(department, paperNumber);
    if (!paper) {
      throw new Error(`Invalid paper combination: Department=${department}, Paper=${paperNumber}`);
    }

    const paperGroup = `${department}_PAPER_${paperNumber}`;
    const sections = [];
    let overallIndex = 0;

    paper.subjects.forEach((subjectName, subjectIdx) => {
      // Questions for this subject
      let subjectPool = [];
      if (Array.isArray(questionBank)) {
        subjectPool = questionBank.filter(q => q.subject === subjectName && q.class === studentClass);
      } else if (questionBank[subjectName]) {
        subjectPool = questionBank[subjectName].filter(q => q.class === studentClass);
      }

      // If bank doesn't have enough, check global master bank
      if (subjectPool.length < 20) {
        const fallbackBank = studentClass === 'SS3' ? global.QUESTION_BANK_SS3 : (studentClass === 'SS2' ? global.QUESTION_BANK_SS2 : global.QUESTION_BANK_SS1);
        if (fallbackBank && fallbackBank[subjectName]) {
          subjectPool = fallbackBank[subjectName].filter(q => q.class === studentClass);
        }
      }

      // Select exactly 20 questions using weighted random sampling
      const selected = selectSubjectQuestions(subjectPool, seed, studentClass, paperGroup, subjectName);

      // Shuffle selected question presentation order (Fisher-Yates) if enabled
      const orderedSelection = selected.slice();
      if (shuffleQuestions) {
        const qOrderPRNG = createPRNG(`QORDER_${seed}_${subjectName}`);
        for (let i = orderedSelection.length - 1; i > 0; i--) {
          const j = Math.floor(qOrderPRNG() * (i + 1));
          const tmp = orderedSelection[i];
          orderedSelection[i] = orderedSelection[j];
          orderedSelection[j] = tmp;
        }
      }

      // PRNG for option shuffling if enabled
      const optPRNG = createPRNG(`OPT_${seed}_${subjectName}`);

      const processedQuestions = orderedSelection.map(q => {
        overallIndex++;
        const itemCopy = JSON.parse(JSON.stringify(q));
        itemCopy.overallIndex = overallIndex;
        itemCopy.sectionIndex = subjectIdx;
        itemCopy.sectionSubject = subjectName;

        if (shuffleOptions) {
          const keys = ['A', 'B', 'C', 'D'];
          // Fisher-yates
          for (let i = keys.length - 1; i > 0; i--) {
            const j = Math.floor(optPRNG() * (i + 1));
            const t = keys[i];
            keys[i] = keys[j];
            keys[j] = t;
          }

          const newOptions = {};
          let newCorrect = 'A';
          keys.forEach((origKey, newIdx) => {
            const letter = String.fromCharCode(65 + newIdx);
            newOptions[letter] = q.options[origKey];
            if (origKey === q.correct_option) {
              newCorrect = letter;
            }
          });
          itemCopy.options = newOptions;
          itemCopy.correct_option = newCorrect;
        }

        return itemCopy;
      });

      sections.push({
        sectionIndex: subjectIdx,
        subject: subjectName,
        targetQuota: 20,
        availableInBank: subjectPool.length,
        selectedCount: processedQuestions.length,
        isQuotaFulfilled: processedQuestions.length >= 20,
        questions: processedQuestions
      });
    });

    const totalQuestions = sections.reduce((sum, sec) => sum + sec.selectedCount, 0);

    return {
      paper,
      department,
      studentClass,
      seedUsed: seed,
      sections,
      totalQuestions
    };
  }

  // Export module
  const engine = {
    SUBJECT_ALIASES,
    normalizeSubject,
    parseWeekSpan,
    matchCurriculumRecord,
    isQuestionEligible,
    filterEligibleQuestions,
    getWeekNum,
    hashSeedToFloat,
    createPRNG,
    selectSubjectQuestions,
    selectPaperQuestions
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = engine;
  }
  global.CBT_QUESTION_SELECTOR = engine;
  global.CBT_CURRICULUM_MATCHER = {
    SUBJECT_ALIASES,
    normalizeSubject,
    parseWeekSpan,
    matchCurriculumRecord,
    isQuestionEligible,
    filterEligibleQuestions
  };

})(typeof window !== 'undefined' ? window : global);
