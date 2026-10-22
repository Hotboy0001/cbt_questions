/**
 * STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
 * Question Bank Data Structure Schema & Seed Samples
 *
 * NOTE: As per project requirements, full question banks are NOT generated in this stage.
 * This file provides the formal data structure specification, validation utility,
 * and representative seed questions across curriculum subjects to demonstrate the workflow.
 */
(function () {
  'use strict';

  /**
   * Question Bank Item Schema Specification:
   * {
   *   id: string (unique identifier e.g. "Q_SS1_MTH_W1_001"),
   *   class: string ("SS1" | "SS2" | "SS3"),
   *   subject: string (exact match to CBT_CURRICULUM subject),
   *   term: string ("First Term"),
   *   week_number: number | string (curriculum week reference),
   *   topic: string (curriculum topic reference),
   *   subtopic: string (specific subtopic covered),
   *   question_text: string (clear question stem),
   *   options: {
   *     A: string,
   *     B: string,
   *     C: string,
   *     D: string
   *   },
   *   correct_option: string ("A" | "B" | "C" | "D"),
   *   explanation: string (detailed step-by-step rationale),
   *   difficulty: string ("easy" | "medium" | "hard"),
   *   cognitive_domain: string ("recall" | "understanding" | "application" | "analysis")
   * }
   */

  const QUESTION_SCHEMA_DEFINITION = {
    type: 'object',
    required: ['id', 'class', 'subject', 'term', 'week_number', 'topic', 'question_text', 'options', 'correct_option'],
    properties: {
      id: { type: 'string' },
      class: { type: 'string', enum: ['SS1', 'SS2', 'SS3'] },
      subject: { type: 'string' },
      term: { type: 'string', enum: ['First Term'] },
      week_number: { type: ['number', 'string'] },
      topic: { type: 'string' },
      subtopic: { type: 'string' },
      question_text: { type: 'string' },
      options: {
        type: 'object',
        required: ['A', 'B', 'C', 'D'],
        properties: {
          A: { type: 'string' },
          B: { type: 'string' },
          C: { type: 'string' },
          D: { type: 'string' }
        }
      },
      correct_option: { type: 'string', enum: ['A', 'B', 'C', 'D'] },
      explanation: { type: 'string' },
      difficulty: { type: 'string', enum: ['easy', 'medium', 'hard'] },
      cognitive_domain: { type: 'string', enum: ['recall', 'understanding', 'application', 'analysis'] }
    }
  };

  /**
   * Validate a single question object against the schema
   */
  function validateQuestion(q) {
    const errors = [];
    if (!q.id || typeof q.id !== 'string') errors.push('Missing or invalid id');
    if (!['SS1', 'SS2', 'SS3'].includes(q.class)) errors.push(`Invalid class: ${q.class}`);
    if (!q.subject || typeof q.subject !== 'string') errors.push('Missing or invalid subject');
    if (q.term !== 'First Term') errors.push(`Invalid term: ${q.term}`);
    if (q.week_number === undefined || q.week_number === null) errors.push('Missing week_number');
    if (!q.topic || typeof q.topic !== 'string') errors.push('Missing or invalid topic');
    if (!q.question_text || typeof q.question_text !== 'string') errors.push('Missing question_text');
    if (!q.options || typeof q.options !== 'object') {
      errors.push('Missing options object');
    } else {
      ['A', 'B', 'C', 'D'].forEach(opt => {
        if (!q.options[opt] || typeof q.options[opt] !== 'string') {
          errors.push(`Missing option ${opt}`);
        }
      });
    }
    if (!['A', 'B', 'C', 'D'].includes(q.correct_option)) {
      errors.push(`Invalid correct_option: ${q.correct_option}`);
    }
    return {
      isValid: errors.length === 0,
      errors
    };
  }

  /**
   * Representative seed question bank samples
   * Designed to link directly with extracted First Term curriculum topics
   */
  const SEED_QUESTIONS = [
    // SS1 - CITIZENSHIP AND HERITAGE STUDIES (Week 1: Introduction to Citizenship & Heritage Studies)
    {
      id: 'SEED_SS1_CHS_001',
      class: 'SS1',
      subject: 'Citizenship and Heritage Studies',
      term: 'First Term',
      week_number: 1,
      topic: 'Introduction to Citizenship & Heritage Studies',
      subtopic: 'Differences between citizenship and heritage',
      question_text: 'Which of the following best distinguishes citizenship from heritage in national development?',
      options: {
        A: 'Citizenship is legally conferred by a state, whereas heritage represents inherited traditions and culture.',
        B: 'Citizenship is purely ancestral, whereas heritage is acquired by writing an examination.',
        C: 'Citizenship guarantees economic wealth, whereas heritage guarantees political freedom.',
        D: 'Citizenship applies exclusively to adults, whereas heritage applies only to infants.'
      },
      correct_option: 'A',
      explanation: 'Citizenship is a legal and political status establishing rights and obligations within a sovereign state, while heritage refers to the cultural artifacts, customs, and ancestral traditions inherited by a society.',
      difficulty: 'medium',
      cognitive_domain: 'understanding'
    },
    // SS1 - BIOLOGY (Week 1: Recognizing Living Things)
    {
      id: 'SEED_SS1_BIO_001',
      class: 'SS1',
      subject: 'Biology',
      term: 'First Term',
      week_number: 1,
      topic: 'Recognizing Living Things',
      subtopic: 'Characteristics of living things',
      question_text: 'An organism responds to an external cold stimulus by shivering to generate body heat. This physiological response demonstrates which characteristic of life?',
      options: {
        A: 'Reproduction',
        B: 'Irritability and homeostasis',
        C: 'Photosynthesis',
        D: 'Chemosynthesis'
      },
      correct_option: 'B',
      explanation: 'Irritability (sensitivity) is the ability of living organisms to detect and respond to stimuli in their environment, which works with homeostasis to regulate internal physiological balance.',
      difficulty: 'easy',
      cognitive_domain: 'recall'
    },
    // SS1 - AGRICULTURAL SCIENCE (Week 1: Meaning and Scope of Agriculture)
    {
      id: 'SEED_SS1_AGR_001',
      class: 'SS1',
      subject: 'Agricultural Science',
      term: 'First Term',
      week_number: 1,
      topic: 'Meaning and Scope of Agriculture',
      subtopic: 'Branches of agriculture',
      question_text: 'Which branch of agricultural science is primarily concerned with the genetic breeding, feeding, and hygienic management of domesticated farm animals?',
      options: {
        A: 'Horticulture',
        B: 'Agronomy',
        C: 'Animal Husbandry',
        D: 'Agricultural Economics'
      },
      correct_option: 'C',
      explanation: 'Animal Husbandry (Animal Science) is the specialized branch of agriculture focused on the breeding, nutrition, welfare, and housing of domesticated livestock.',
      difficulty: 'easy',
      cognitive_domain: 'recall'
    },
    // SS1 - ENGLISH LANGUAGE (Week 1: Spoken English & Oral Composition)
    {
      id: 'SEED_SS1_ENG_001',
      class: 'SS1',
      subject: 'English Language',
      term: 'First Term',
      week_number: 1,
      topic: 'Spoken English: Oral Composition Skills I (Narrative)',
      subtopic: 'Vocabulary Associated with the Home',
      question_text: 'Choose the option that represents the correctly formed plural noun for the item commonly stored in the wardrobe:',
      options: {
        A: 'Pajamas / Scarfes',
        B: 'Handkerchieves / Scarves',
        C: 'Trousers / Scarf',
        D: 'Wardrobe / Shelves'
      },
      correct_option: 'B',
      explanation: 'Nouns ending in "-f" or "-fe" frequently form plurals with "-ves", such as handkerchief -> handkerchiefs/handkerchieves and scarf -> scarves.',
      difficulty: 'medium',
      cognitive_domain: 'application'
    },
    // SS1 - PHYSICS (Week 1: Fundamentals and Derived Quantities and Units)
    {
      id: 'SEED_SS1_PHY_001',
      class: 'SS1',
      subject: 'Physics',
      term: 'First Term',
      week_number: 1,
      topic: 'Fundamentals and Derived Quantities and Units',
      subtopic: 'Derived SI units',
      question_text: 'Which of the following combinations contains ONLY fundamental physical quantities?',
      options: {
        A: 'Mass, Velocity, Time',
        B: 'Length, Mass, Thermodynamic Temperature',
        C: 'Force, Acceleration, Length',
        D: 'Electric Current, Density, Volume'
      },
      correct_option: 'B',
      explanation: 'Length, mass, time, electric current, thermodynamic temperature, amount of substance, and luminous intensity are the seven fundamental SI physical quantities.',
      difficulty: 'easy',
      cognitive_domain: 'recall'
    },
    // SS1 - CHEMISTRY (Week 1: Introduction to Chemistry)
    {
      id: 'SEED_SS1_CHM_001',
      class: 'SS1',
      subject: 'Chemistry',
      term: 'First Term',
      week_number: 1,
      topic: 'Introduction to Chemistry',
      subtopic: 'Branches of Chemistry',
      question_text: 'Which branch of chemistry investigates reaction rates, equilibrium, thermodynamics, and energy changes during chemical transformations?',
      options: {
        A: 'Organic Chemistry',
        B: 'Inorganic Chemistry',
        C: 'Physical Chemistry',
        D: 'Analytical Chemistry'
      },
      correct_option: 'C',
      explanation: 'Physical chemistry applies the principles and theories of physics to chemical systems, studying reaction kinetics, energy exchanges, and thermodynamics.',
      difficulty: 'easy',
      cognitive_domain: 'recall'
    },
    // SS1 - GENERAL MATHEMATICS (Week 1: Number Base System)
    {
      id: 'SEED_SS1_MTH_001',
      class: 'SS1',
      subject: 'General Mathematics',
      term: 'First Term',
      week_number: 1,
      topic: 'Number Base System',
      subtopic: 'Conversion from one base to base 10',
      question_text: 'Convert the binary number 11011₂ to a number in base 10:',
      options: {
        A: '25',
        B: '27',
        C: '29',
        D: '31'
      },
      correct_option: 'B',
      explanation: '11011₂ = (1 × 2⁴) + (1 × 2³) + (0 × 2²) + (1 × 2¹) + (1 × 2⁰) = 16 + 8 + 0 + 2 + 1 = 27₁₀.',
      difficulty: 'medium',
      cognitive_domain: 'application'
    },
    // SS1 - DIGITAL TECHNOLOGIES (Week 1: Introduction to Digital Technologies)
    {
      id: 'SEED_SS1_DGT_001',
      class: 'SS1',
      subject: 'Digital Technologies',
      term: 'First Term',
      week_number: 1,
      topic: 'Introduction to Digital Technologies',
      subtopic: 'Relevance in modern society',
      question_text: 'In digital computing architecture, which unit is responsible for decoding instructions and coordinating the flow of signals across hardware subsystems?',
      options: {
        A: 'Arithmetic Logic Unit (ALU)',
        B: 'Control Unit (CU)',
        C: 'Random Access Memory (RAM)',
        D: 'Read Only Memory (ROM)'
      },
      correct_option: 'B',
      explanation: 'The Control Unit (CU) of the central processing unit coordinates operations, decodes instructions from memory, and directs data movement between CPU components.',
      difficulty: 'easy',
      cognitive_domain: 'understanding'
    },
    // SS1 - FINANCIAL ACCOUNTING (Week 1: Introduction to Financial Accounting)
    {
      id: 'SEED_SS1_ACC_001',
      class: 'SS1',
      subject: 'Financial Accounting',
      term: 'First Term',
      week_number: 1,
      topic: 'Introduction to Financial Accounting',
      subtopic: 'Accounting concepts and principles',
      question_text: 'The accounting convention which dictates that revenue should only be recognized when realized and all anticipated losses accounted for immediately is the:',
      options: {
        A: 'Going Concern Concept',
        B: 'Prudence (Conservatism) Concept',
        C: 'Business Entity Concept',
        D: 'Historical Cost Concept'
      },
      correct_option: 'B',
      explanation: 'The prudence concept requires that financial statements exercise caution: anticipate no profit until realized, while providing for all known expenses and liabilities.',
      difficulty: 'medium',
      cognitive_domain: 'understanding'
    },
    // SS1 - COMMERCE (Week 1: Introduction to Commerce)
    {
      id: 'SEED_SS1_COM_001',
      class: 'SS1',
      subject: 'Commerce',
      term: 'First Term',
      week_number: 1,
      topic: 'Introduction to Commerce',
      subtopic: 'Aids to trade',
      question_text: 'Which aid to trade bridges the time gap between production and ultimate consumption by providing safe storage of goods?',
      options: {
        A: 'Banking',
        B: 'Transportation',
        C: 'Warehousing',
        D: 'Advertising'
      },
      correct_option: 'C',
      explanation: 'Warehousing provides storage facilities to hold goods until they are demanded, thus overcoming the time barrier between production and purchase.',
      difficulty: 'easy',
      cognitive_domain: 'recall'
    },
    // SS1 - GOVERNMENT (Week 1: Meaning, Nature and Scope of Government)
    {
      id: 'SEED_SS1_GOV_001',
      class: 'SS1',
      subject: 'Government',
      term: 'First Term',
      week_number: 1,
      topic: 'Meaning, Nature and Scope of Government',
      subtopic: 'Functions of government as an institution of the state',
      question_text: 'When viewed as an academic discipline of the social sciences, Government focuses primarily on:',
      options: {
        A: 'The psychological emotions of political candidates',
        B: 'The systematic study of state institutions, political theories, and public governance',
        C: 'The commercial exchange of commodities between merchants',
        D: 'The biological evolution of primate communities'
      },
      correct_option: 'B',
      explanation: 'As a field of study, Government analyzes the principles, systems, structures, and dynamics of the state, public administration, and political behavior.',
      difficulty: 'easy',
      cognitive_domain: 'understanding'
    },
    // SS1 - MARKETING (Week 1: Introduction to Marketing)
    {
      id: 'SEED_SS1_MKT_001',
      class: 'SS1',
      subject: 'Marketing',
      term: 'First Term',
      week_number: 1,
      topic: 'Introduction to Marketing',
      subtopic: 'Functions of marketing',
      question_text: 'In commercial operations, marketing begins with:',
      options: {
        A: 'Mass factory production of goods',
        B: 'Identification of consumer needs and wants',
        C: 'Television advertising campaigns',
        D: 'Warehouse stock auditing'
      },
      correct_option: 'B',
      explanation: 'The modern marketing concept emphasizes that commercial activities must start with understanding consumer demands and preferences before manufacturing.',
      difficulty: 'easy',
      cognitive_domain: 'understanding'
    },
    // SS1 - ECONOMICS (Week 1: Meaning of Economics and Basic Concepts)
    {
      id: 'SEED_SS1_ECO_001',
      class: 'SS1',
      subject: 'Economics',
      term: 'First Term',
      week_number: 1,
      topic: 'Meaning of Economics and Basic Concepts',
      subtopic: 'Scarcity, choice and opportunity cost',
      question_text: 'A student decides to spend ₦5,000 on a textbook rather than attending a concert. In economic analysis, the satisfaction foregone from the concert is known as the:',
      options: {
        A: 'Explicit financial liability',
        B: 'Marginal revenue',
        C: 'Opportunity cost',
        D: 'Sunk monetary cost'
      },
      correct_option: 'C',
      explanation: 'Opportunity cost is the real cost of an action expressed in terms of the next best alternative sacrificed or foregone.',
      difficulty: 'easy',
      cognitive_domain: 'application'
    },
    // SS1 - CHRISTIAN RELIGIOUS STUDIES (Week 1: The Sovereignty of God)
    {
      id: 'SEED_SS1_CRS_001',
      class: 'SS1',
      subject: 'Christian Religious Studies',
      term: 'First Term',
      week_number: 1,
      topic: 'The Sovereignty of God',
      subtopic: 'Biblical account of creation',
      question_text: 'According to the Genesis creation account in the Bible, humanity was created in the image of God with the divine mandate to:',
      options: {
        A: 'Build military fortified fortresses',
        B: 'Exercise responsible stewardship and dominion over creation',
        C: 'Abandon natural resources completely',
        D: 'Isolate themselves from all biological organisms'
      },
      correct_option: 'B',
      explanation: 'In Genesis 1:28, God blesses mankind and charges them with stewardship, multiplying and replenishing the earth with godly care.',
      difficulty: 'easy',
      cognitive_domain: 'recall'
    },
    // SS1 - LITERATURE IN ENGLISH (Week 1: Introduction to Literature)
    {
      id: 'SEED_SS1_LIT_001',
      class: 'SS1',
      subject: 'Literature in English',
      term: 'First Term',
      week_number: 1,
      topic: 'Introduction to Literature',
      subtopic: 'Functions and genres of literature',
      question_text: 'Which major genre of imaginative literature is structured primarily for live performance by actors on stage before an audience?',
      options: {
        A: 'Prose fiction',
        B: 'Poetry',
        C: 'Drama',
        D: 'Expository essay'
      },
      correct_option: 'C',
      explanation: 'Drama is written in dialogue format with stage directions specifically intended to be dramatized by actors before spectators.',
      difficulty: 'easy',
      cognitive_domain: 'recall'
    },
    // SS1 - FURTHER MATHEMATICS (Week 1: Indices and Logarithms)
    {
      id: 'SEED_SS1_FMT_001',
      class: 'SS1',
      subject: 'Further Mathematics',
      term: 'First Term',
      week_number: 1,
      topic: 'Indices and Logarithms',
      subtopic: 'Laws of indices and simplification',
      question_text: 'Simplify: (81)^(3/4) × (27)^(-2/3):',
      options: {
        A: '3',
        B: '9',
        C: '1/3',
        D: '27'
      },
      correct_option: 'A',
      explanation: '81^(3/4) = (3⁴)^(3/4) = 3³ = 27. 27^(-2/3) = (3³)^(-2/3) = 3⁻² = 1/9. 27 × (1/9) = 3.',
      difficulty: 'medium',
      cognitive_domain: 'application'
    },
    // SS1 - GEOGRAPHY (Week 1: Introduction to Geography)
    {
      id: 'SEED_SS1_GEO_001',
      class: 'SS1',
      subject: 'Geography',
      term: 'First Term',
      week_number: 1,
      topic: 'Introduction to Geography',
      subtopic: 'Meaning and branches of geography',
      question_text: 'The branch of geography that studies physical landscapes, landforms, weather, climates, and soil formations is known as:',
      options: {
        A: 'Human Geography',
        B: 'Physical Geography',
        C: 'Regional Economic Geography',
        D: 'Cartography'
      },
      correct_option: 'B',
      explanation: 'Physical Geography examines the natural processes and spatial distribution of environmental phenomena like landforms, hydrology, climate, and biosphere.',
      difficulty: 'easy',
      cognitive_domain: 'recall'
    }
  ];

  const questionBankModule = {
    SCHEMA: QUESTION_SCHEMA_DEFINITION,
    validateQuestion,
    SEED_QUESTIONS
  };

  if (typeof window !== 'undefined') {
    window.CBT_QUESTION_BANK = questionBankModule;
  }
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = questionBankModule;
  }
})();
