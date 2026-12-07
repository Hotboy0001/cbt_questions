/**
 * STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
 * Paper Combinations & Department Configurations
 * Authoritative mapping per official curriculum guidelines
 */
(function () {
  'use strict';

  const DEPARTMENTS = {
    SCIENCE: 'Science Department',
    COMMERCIAL: 'Commercial Department',
    ARTS: 'Arts & Humanities Department'
  };

  const CLASSES = ['SS1', 'SS2', 'SS3'];

  /**
   * Dynamic calculation helper for paper totals
   * 3-subject papers: 60 questions, 45 minutes
   * 2-subject papers: 40 questions, 30 minutes
   */
  function calculatePaperTotals(subjects, defaultQuestionsPerSubject = 20) {
    const totalQuestions = subjects.length * defaultQuestionsPerSubject;
    let durationMinutes = 30;
    if (subjects.length === 3) {
      durationMinutes = 45;
    } else if (subjects.length === 2) {
      durationMinutes = 30;
    } else {
      durationMinutes = Math.round(subjects.length * 15);
    }
    return {
      totalQuestions,
      durationMinutes
    };
  }

  const PAPER_COMBINATIONS = {
    SCIENCE: [
      {
        paperNumber: 1,
        id: 'sci_p1',
        title: 'Paper 1: Citizenship, Biology & Agriculture',
        subjects: ['Citizenship and Heritage Studies', 'Biology', 'Agricultural Science'],
        durationMinutes: 45,
        defaultQuestionsPerSubject: 20,
        description: 'Comprehensive paper covering core civic heritage, biological systems, and agricultural production principles.'
      },
      {
        paperNumber: 2,
        id: 'sci_p2',
        title: 'Paper 2: English Language, Physics & Chemistry',
        subjects: ['English Language', 'Physics', 'Chemistry'],
        durationMinutes: 45,
        defaultQuestionsPerSubject: 20,
        description: 'Core communication skills and physical/chemical sciences assessment.'
      },
      {
        paperNumber: 3,
        id: 'sci_p3',
        title: 'Paper 3: Economics, Further Mathematics & Geography',
        subjects: ['Economics', 'Further Mathematics', 'Geography'],
        durationMinutes: 45,
        defaultQuestionsPerSubject: 20,
        description: 'Advanced quantitative analysis, macroeconomic systems, and physical/regional geography.'
      },
      {
        paperNumber: 4,
        id: 'sci_p4',
        title: 'Paper 4: General Mathematics & Digital Technologies',
        subjects: ['General Mathematics', 'Digital Technologies'],
        durationMinutes: 30,
        defaultQuestionsPerSubject: 20,
        sharedGroupKey: 'SHARED_MATH_DIGITAL',
        description: 'Universal cross-departmental paper covering general mathematical processes and modern computing technologies.'
      },
      {
        paperNumber: 5,
        id: 'sci_p5',
        title: 'Paper 5: Diction (Oral English)',
        subjects: ['Diction (Oral English)'],
        durationMinutes: 15,
        defaultQuestionsPerSubject: 20,
        sharedGroupKey: 'SHARED_DICTION',
        description: 'Universal cross-departmental oral phonology paper covering consonant sounds, consonant clusters, vowels, phonemic transcription, and stress patterns.'
      }
    ],

    COMMERCIAL: [
      {
        paperNumber: 1,
        id: 'com_p1',
        title: 'Paper 1: Citizenship & Financial Accounting',
        subjects: ['Citizenship and Heritage Studies', 'Financial Accounting'],
        durationMinutes: 30,
        defaultQuestionsPerSubject: 20,
        description: 'Foundations of Nigerian civic responsibility and financial bookkeeping/accounting.'
      },
      {
        paperNumber: 2,
        id: 'com_p2',
        title: 'Paper 2: English Language & Commerce',
        subjects: ['English Language', 'Commerce'],
        durationMinutes: 30,
        defaultQuestionsPerSubject: 20,
        description: 'Commercial communications, trading principles, and financial institutions.'
      },
      {
        paperNumber: 3,
        id: 'com_p3',
        title: 'Paper 3: Economics, Government & Marketing',
        subjects: ['Economics', 'Government', 'Marketing'],
        durationMinutes: 45,
        defaultQuestionsPerSubject: 20,
        description: 'Macroeconomics, national governance frameworks, and marketing management.'
      },
      {
        paperNumber: 4,
        id: 'com_p4',
        title: 'Paper 4: General Mathematics & Digital Technologies',
        subjects: ['General Mathematics', 'Digital Technologies'],
        durationMinutes: 30,
        defaultQuestionsPerSubject: 20,
        sharedGroupKey: 'SHARED_MATH_DIGITAL',
        description: 'Universal cross-departmental paper covering general mathematical processes and modern computing technologies.'
      },
      {
        paperNumber: 5,
        id: 'com_p5',
        title: 'Paper 5: Diction (Oral English)',
        subjects: ['Diction (Oral English)'],
        durationMinutes: 15,
        defaultQuestionsPerSubject: 20,
        sharedGroupKey: 'SHARED_DICTION',
        description: 'Universal cross-departmental oral phonology paper covering consonant sounds, consonant clusters, vowels, phonemic transcription, and stress patterns.'
      }
    ],

    ARTS: [
      {
        paperNumber: 1,
        id: 'art_p1',
        title: 'Paper 1: Citizenship & Christian Religious Studies',
        subjects: ['Citizenship and Heritage Studies', 'Christian Religious Studies'],
        durationMinutes: 30,
        defaultQuestionsPerSubject: 20,
        description: 'Ethical, moral, civic values, and Christian theological principles in nation-building.'
      },
      {
        paperNumber: 2,
        id: 'art_p2',
        title: 'Paper 2: English Language & Government',
        subjects: ['English Language', 'Government'],
        durationMinutes: 30,
        defaultQuestionsPerSubject: 20,
        description: 'Language mastery, political institutions, constitution, and statecraft.'
      },
      {
        paperNumber: 3,
        id: 'art_p3',
        title: 'Paper 3: Economics & Literature in English',
        subjects: ['Economics', 'Literature in English'],
        durationMinutes: 30,
        defaultQuestionsPerSubject: 20,
        description: 'Economic reasoning, literary appreciation, drama, poetry, and prose analysis.'
      },
      {
        paperNumber: 4,
        id: 'art_p4',
        title: 'Paper 4: General Mathematics & Digital Technologies',
        subjects: ['General Mathematics', 'Digital Technologies'],
        durationMinutes: 30,
        defaultQuestionsPerSubject: 20,
        sharedGroupKey: 'SHARED_MATH_DIGITAL',
        description: 'Universal cross-departmental paper covering general mathematical processes and modern computing technologies.'
      },
      {
        paperNumber: 5,
        id: 'art_p5',
        title: 'Paper 5: Diction (Oral English)',
        subjects: ['Diction (Oral English)'],
        durationMinutes: 15,
        defaultQuestionsPerSubject: 20,
        sharedGroupKey: 'SHARED_DICTION',
        description: 'Universal cross-departmental oral phonology paper covering consonant sounds, consonant clusters, vowels, phonemic transcription, and stress patterns.'
      }
    ]
  };

  /**
   * Helper to retrieve paper configuration by department and paper number
   * Computes dynamic totals rather than relying on hardcoded values
   */
  function getPaper(department, paperNumber) {
    const deptPapers = PAPER_COMBINATIONS[department];
    if (!deptPapers) return null;
    const paper = deptPapers.find(p => p.paperNumber === parseInt(paperNumber, 10));
    if (!paper) return null;
    const totals = calculatePaperTotals(paper.subjects, paper.defaultQuestionsPerSubject || 20);
    return Object.assign({}, paper, {
      totalQuestions: totals.totalQuestions,
      durationMinutes: totals.durationMinutes
    });
  }

  const paperConfigModule = {
    DEPARTMENTS,
    CLASSES,
    PAPER_COMBINATIONS,
    calculatePaperTotals,
    getPaper
  };

  if (typeof window !== 'undefined') {
    window.CBT_PAPERS = paperConfigModule;
  }
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = paperConfigModule;
  }
})();
