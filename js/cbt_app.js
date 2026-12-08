/**
 * STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
 * Application Controller & Workflow Engine
 *
 * Implements:
 * - Dynamic examination paper configuration (45 mins for 3 subjects, 30 mins for 2 subjects)
 * - Safe seeded question selection with option shuffling
 * - Answer key encapsulation (correct answers never exposed in DOM or public client state)
 * - Real-time countdown timer with auto-submit strictly on timer expiry
 * - Focus loss never auto-submits; it activates the invigilator-authorized security lock
 * - localStorage persistence for interrupted attempt auto-recovery
 * - Retake lock preventing second attempts for completed papers on this device
 * - Accessible keyboard navigation (A-D, Left/Right arrow keys, F)
 * - Clean Statement of Result with print stylesheet and zero answers revealed
 */
(function () {
  'use strict';

  // Storage Keys
  const STORAGE_ACTIVE_KEY = 'SHIS_CBT_ACTIVE_SESSION';
  const STORAGE_COMPLETED_KEY = 'SHIS_CBT_COMPLETED_ATTEMPTS';

  // Application State
  const state = {
    attemptId: null,
    isPortalUnlocked: false,
    candidate: {
      fullName: '',
      regNumber: '',
      department: 'SCIENCE',
      class: 'SS1',
      paperNumber: 1
    },
    examPaper: null,
    currentSectionIndex: 0,
    currentQuestionIndex: 0,
    answers: {}, // question.id => 'A' | 'B' | 'C' | 'D'
    flagged: {}, // question.id => boolean
    deadline: null,
    timeRemainingSeconds: 0,
    timerInterval: null,
    isSubmitted: false,
    startTime: null,
    endTime: null
  };

  // Grading Scale (WAEC / NECO / NERDC Standard)
  function calculateGrade(percentage) {
    if (percentage >= 75) return { grade: 'A1', remark: 'Excellent' };
    if (percentage >= 70) return { grade: 'B2', remark: 'Very Good' };
    if (percentage >= 65) return { grade: 'B3', remark: 'Good' };
    if (percentage >= 60) return { grade: 'C4', remark: 'Credit' };
    if (percentage >= 55) return { grade: 'C5', remark: 'Credit' };
    if (percentage >= 50) return { grade: 'C6', remark: 'Credit' };
    if (percentage >= 45) return { grade: 'D7', remark: 'Pass' };
    if (percentage >= 40) return { grade: 'E8', remark: 'Pass' };
    return { grade: 'F9', remark: 'Fail' };
  }

  // DOM Elements Cache
  let el = {};

  function initDOMElements() {
    el = {
      portalGateScreen: document.getElementById('portal-gate-screen'),
      portalGateForm: document.getElementById('portal-gate-form'),
      portalGatePinInput: document.getElementById('portal-gate-pin-input'),
      portalGateError: document.getElementById('portal-gate-error'),
      portalGateUnlockBtn: document.getElementById('portal-gate-unlock-btn'),
      loginScreen: document.getElementById('login-screen'),
      cbtScreen: document.getElementById('cbt-screen'),
      resultScreen: document.getElementById('result-screen'),
      modalOverlay: document.getElementById('modal-overlay'),
      resumeModalOverlay: document.getElementById('resume-modal-overlay'),

      // Inputs
      studentNameInput: document.getElementById('student-name'),
      regNumberInput: document.getElementById('reg-number'),
      departmentSelect: document.getElementById('department-select'),
      classSelect: document.getElementById('class-select'),
      paperSelect: document.getElementById('paper-select'),
      paperDescription: document.getElementById('paper-description'),
      startBtn: document.getElementById('start-btn'),
      loginError: document.getElementById('login-error'),
      lockError: document.getElementById('lock-error'),

      // Info bar & Timer
      dispStudentName: document.getElementById('disp-student-name'),
      dispRegNum: document.getElementById('disp-reg-num'),
      dispPaperTitle: document.getElementById('disp-paper-title'),
      timerBox: document.getElementById('timer-box-container'),
      timerDisplay: document.getElementById('timer-display'),
      progressText: document.getElementById('progress-text'),
      overallProgressBar: document.getElementById('overall-progress-bar'),

      // Sections & Question Card
      subjectTabsContainer: document.getElementById('subject-tabs-container'),
      sectionTitle: document.getElementById('section-title'),
      questionNumberBadge: document.getElementById('question-number-badge'),
      curriculumTopicBadge: document.getElementById('curriculum-topic-badge'),
      questionBody: document.getElementById('question-body'),
      optionsList: document.getElementById('options-list'),
      matrixContainer: document.getElementById('matrix-container'),

      // Navigation & Action Buttons
      prevBtn: document.getElementById('prev-btn'),
      nextBtn: document.getElementById('next-btn'),
      clearBtn: document.getElementById('clear-btn'),
      flagBtn: document.getElementById('flag-btn'),
      submitExamBtn: document.getElementById('submit-exam-btn'),

      // Submission Modal
      modalContent: document.getElementById('modal-summary-content'),
      modalCancelBtn: document.getElementById('modal-cancel-btn'),
      modalConfirmBtn: document.getElementById('modal-confirm-btn'),

      // Resume Modal
      resumeModalContent: document.getElementById('resume-modal-content'),
      resumeConfirmBtn: document.getElementById('resume-confirm-btn'),

      // Statement of Result
      resStudentName: document.getElementById('res-student-name'),
      resRegNum: document.getElementById('res-reg-num'),
      resDeptClass: document.getElementById('res-dept-class'),
      resPaperTitle: document.getElementById('res-paper-title'),
      resTimestamp: document.getElementById('res-timestamp'),
      resTimeTaken: document.getElementById('res-time-taken'),
      resSecurityAudit: document.getElementById('res-security-audit'),
      resultTableBody: document.getElementById('result-table-body'),
      overallScoreBox: document.getElementById('overall-score-box'),
      printResultBtn: document.getElementById('print-result-btn'),
      newExamBtn: document.getElementById('new-exam-btn'),
      securityOverlay: document.getElementById('security-overlay')
    };
  }

  // Helper: Retrieve Active Question Bank for Class
  function getBankForClass(studentClass) {
    if (studentClass === 'SS3') return window.QUESTION_BANK_SS3 || {};
    if (studentClass === 'SS2') return window.QUESTION_BANK_SS2 || {};
    return window.QUESTION_BANK_SS1 || {};
  }

  // Helper: Generate Attempt Lock Key
  function getAttemptLockKey(regNumber, studentClass, department, paperNumber) {
    const cleanReg = (regNumber || '').trim().toUpperCase().replace(/\s+/g, '_');
    if (window.CBT_PAPERS && typeof window.CBT_PAPERS.getPaper === 'function') {
      const paper = window.CBT_PAPERS.getPaper(department, paperNumber);
      if (paper && paper.sharedGroupKey) {
        return `${cleanReg}_${studentClass}_${paper.sharedGroupKey}`;
      }
    }
    return `${cleanReg}_${studentClass}_${department}_P${paperNumber}`;
  }

  // Check if an attempt is already submitted and locked
  function isAttemptLocked(regNumber, studentClass, department, paperNumber) {
    try {
      const raw = localStorage.getItem(STORAGE_COMPLETED_KEY);
      if (!raw) return null;
      const completed = JSON.parse(raw);
      const key = getAttemptLockKey(regNumber, studentClass, department, paperNumber);
      return completed[key] || null;
    } catch (e) {
      return null;
    }
  }

  // Record a completed attempt in localStorage
  function recordCompletedAttempt(attemptData) {
    try {
      const raw = localStorage.getItem(STORAGE_COMPLETED_KEY);
      const completed = raw ? JSON.parse(raw) : {};
      const key = getAttemptLockKey(
        attemptData.candidate.regNumber,
        attemptData.candidate.class,
        attemptData.candidate.department,
        attemptData.candidate.paperNumber
      );
      completed[key] = {
        attemptId: attemptData.attemptId || null,
        candidateName: attemptData.candidate.fullName,
        regNumber: attemptData.candidate.regNumber.toUpperCase(),
        class: attemptData.candidate.class,
        department: attemptData.candidate.department,
        paperNumber: attemptData.candidate.paperNumber,
        submittedAt: new Date().toISOString(),
        totalScore: attemptData.totalCorrect,
        totalQuestions: attemptData.totalQuestions,
        percentage: attemptData.overallPct,
        grade: attemptData.overallGrade.grade,
        securitySummary: attemptData.securitySummary || null
      };
      localStorage.setItem(STORAGE_COMPLETED_KEY, JSON.stringify(completed));
    } catch (e) {
      console.warn('Could not record completed attempt to localStorage:', e);
    }
  }

  // Update Paper Options & Dynamic Summary on Start Screen
  function updatePaperOptions() {
    if (!window.CBT_PAPERS) return;
    const dept = el.departmentSelect.value;
    const papers = window.CBT_PAPERS.PAPER_COMBINATIONS[dept] || [];
    el.paperSelect.innerHTML = '';
    papers.forEach(p => {
      const opt = document.createElement('option');
      opt.value = p.paperNumber;
      const duration = p.subjects.length === 3 ? 45 : (p.subjects.length === 2 ? 30 : p.subjects.length * 15);
      const totalQ = p.subjects.length * 20;
      opt.textContent = `${p.title} (${totalQ} Qs • ${duration} mins)`;
      el.paperSelect.appendChild(opt);
    });
    updatePaperDescription();
  }

  function updatePaperDescription() {
    if (!window.CBT_PAPERS) return;
    const dept = el.departmentSelect.value;
    const paperNum = parseInt(el.paperSelect.value, 10);
    const paper = window.CBT_PAPERS.getPaper(dept, paperNum);
    if (!paper) return;

    const totalQuestions = paper.subjects.length * (paper.defaultQuestionsPerSubject || 20);
    const durationMinutes = paper.subjects.length === 3 ? 45 : (paper.subjects.length === 2 ? 30 : paper.subjects.length * 15);

    // Build accessible, dynamic summary
    el.paperDescription.innerHTML = '';

    const titleEl = document.createElement('div');
    titleEl.style.fontWeight = '700';
    titleEl.style.color = 'var(--primary-navy)';
    titleEl.style.marginBottom = '6px';
    titleEl.textContent = paper.title;
    el.paperDescription.appendChild(titleEl);

    const subList = document.createElement('div');
    subList.innerHTML = `<strong>Subjects:</strong> ${paper.subjects.map(s => escapeHtml(s) + ' (20 Qs)').join(' • ')}`;
    el.paperDescription.appendChild(subList);

    const descEl = document.createElement('div');
    descEl.style.fontSize = '0.82rem';
    descEl.style.color = 'var(--text-muted)';
    descEl.style.marginTop = '4px';
    descEl.textContent = paper.description;
    el.paperDescription.appendChild(descEl);

    const badgesContainer = document.createElement('div');
    badgesContainer.className = 'paper-summary-badges';
    badgesContainer.innerHTML = `
      <span class="summary-badge">📝 Total: ${totalQuestions} Questions</span>
      <span class="summary-badge">⏱ Duration: ${durationMinutes} Minutes</span>
      <span class="summary-badge">🎯 Pass Mark: 50% (C6)</span>
    `;
    el.paperDescription.appendChild(badgesContainer);

    // Check for attempt lock right away if registration number is filled
    checkLockStatus();
  }

  function checkLockStatus() {
    const reg = (el.regNumberInput.value || '').trim();
    if (!reg) {
      el.lockError.classList.add('hidden');
      return;
    }
    const studentClass = el.classSelect.value;
    const dept = el.departmentSelect.value;
    const paperNum = parseInt(el.paperSelect.value, 10);
    const locked = isAttemptLocked(reg, studentClass, dept, paperNum);
    if (locked) {
      const dateStr = new Date(locked.submittedAt).toLocaleString('en-NG', { dateStyle: 'medium', timeStyle: 'short' });
      el.lockError.textContent = `Examination Retake Locked: Candidate ${locked.regNumber} has already completed and submitted ${locked.class} ${locked.department} Paper ${locked.paperNumber} on ${dateStr} (Score: ${locked.totalScore}/${locked.totalQuestions}, Grade: ${locked.grade}). Examination policy permits only one submission per paper on this device.`;
      el.lockError.classList.remove('hidden');
      el.startBtn.disabled = true;
    } else {
      el.lockError.classList.add('hidden');
      el.startBtn.disabled = false;
    }
  }

  function showLoginError(msg) {
    if (!msg) {
      el.loginError.classList.add('hidden');
      el.loginError.textContent = '';
    } else {
      el.loginError.textContent = msg;
      el.loginError.classList.remove('hidden');
    }
  }

  function showPortalGate() {
    state.isPortalUnlocked = false;
    if (el.portalGateError) {
      el.portalGateError.classList.add('hidden');
      el.portalGateError.textContent = '';
    }
    if (el.portalGatePinInput) {
      el.portalGatePinInput.value = '';
    }
    if (el.portalGateScreen) {
      el.portalGateScreen.classList.remove('hidden');
    }
    if (el.loginScreen) {
      el.loginScreen.classList.add('hidden');
    }
    if (el.cbtScreen) {
      el.cbtScreen.classList.add('hidden');
    }
    if (el.resultScreen) {
      el.resultScreen.classList.add('hidden');
    }
    if (el.portalGatePinInput) {
      setTimeout(() => el.portalGatePinInput.focus(), 50);
    }
  }

  function hidePortalGateAndShowLogin() {
    if (el.portalGateError) {
      el.portalGateError.classList.add('hidden');
      el.portalGateError.textContent = '';
    }
    if (el.portalGatePinInput) {
      el.portalGatePinInput.value = '';
    }
    if (el.portalGateScreen) {
      el.portalGateScreen.classList.add('hidden');
    }
    if (el.loginScreen) {
      el.loginScreen.classList.remove('hidden');
    }
    if (el.studentNameInput) {
      setTimeout(() => el.studentNameInput.focus(), 50);
    }
  }

  function handlePortalGateUnlock(e) {
    if (e && typeof e.preventDefault === 'function') {
      e.preventDefault();
    }
    const rawPin = el.portalGatePinInput ? el.portalGatePinInput.value : '';
    const isValid = Boolean(
      window.CBT_ANTI_CHEAT &&
      typeof window.CBT_ANTI_CHEAT.verifyPin === 'function' &&
      window.CBT_ANTI_CHEAT.verifyPin(rawPin)
    );

    if (!isValid) {
      state.isPortalUnlocked = false;
      if (el.portalGateError) {
        el.portalGateError.textContent = 'Incorrect invigilator PIN. Please obtain the current authorization PIN from an exam supervisor.';
        el.portalGateError.classList.remove('hidden');
      }
      if (el.portalGatePinInput) {
        el.portalGatePinInput.value = '';
        el.portalGatePinInput.focus();
      }
      return false;
    }

    state.isPortalUnlocked = true;
    hidePortalGateAndShowLogin();
    return true;
  }

  // Start Examination Handler
  function handleStartExam() {
    if (!state.isPortalUnlocked) {
      showPortalGate();
      return;
    }
    const fullName = el.studentNameInput.value.trim();
    const regNumber = el.regNumberInput.value.trim().toUpperCase();
    const department = el.departmentSelect.value;
    const studentClass = el.classSelect.value;
    const paperNumber = parseInt(el.paperSelect.value, 10);

    if (!fullName) {
      showLoginError('Please enter candidate full name.');
      el.studentNameInput.focus();
      return;
    }
    if (!regNumber) {
      showLoginError('Please enter student registration number (e.g. SHIS/SS1/014).');
      el.regNumberInput.focus();
      return;
    }

    // Verify retake lock
    const locked = isAttemptLocked(regNumber, studentClass, department, paperNumber);
    if (locked) {
      checkLockStatus();
      return;
    }

    showLoginError(null);

    // Reset anti-cheat state for the genuinely new examination attempt
    if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.resetSecurityForNewAttempt === 'function') {
      window.CBT_ANTI_CHEAT.resetSecurityForNewAttempt();
    }

    state.candidate = {
      fullName,
      regNumber,
      department,
      class: studentClass,
      paperNumber
    };

    // Load and prepare paper
    try {
      const questionBank = getBankForClass(studentClass);
      const attemptSeed = `${regNumber}_${Date.now()}_${Math.random().toString(36).slice(2, 10)}`;
      const rawPaper = window.CBT_QUESTION_SELECTOR.selectPaperQuestions({
        department,
        paperNumber,
        class: studentClass,
        seed: attemptSeed,
        questionBank,
        shuffleQuestions: true,
        shuffleOptions: true
      });

      // Security Encapsulation:
      // Strip correct_option and teacher explanation from candidate-facing state
      const sanitizedSections = rawPaper.sections.map(sec => ({
        sectionIndex: sec.sectionIndex,
        subject: sec.subject,
        targetQuota: sec.targetQuota,
        selectedCount: sec.selectedCount,
        questions: sec.questions.map(q => ({
          id: q.id,
          class: q.class,
          subject: q.subject,
          term: q.term,
          source_week: q.source_week,
          exact_source_topic: q.exact_source_topic,
          difficulty: q.difficulty,
          question_text: q.question_text,
          options: Object.assign({}, q.options),
          overallIndex: q.overallIndex,
          sectionIndex: q.sectionIndex,
          sectionSubject: q.sectionSubject
        }))
      }));

      // Calculate dynamic total questions and duration
      const totalQuestions = sanitizedSections.reduce((sum, s) => sum + s.questions.length, 0);
      const durationMinutes = sanitizedSections.length === 3 ? 45 : (sanitizedSections.length === 2 ? 30 : sanitizedSections.length * 15);

      state.examPaper = {
        paper: Object.assign({}, rawPaper.paper, { totalQuestions, durationMinutes }),
        department,
        studentClass,
        seedUsed: attemptSeed,
        sections: sanitizedSections,
        totalQuestions
      };

      state.currentSectionIndex = 0;
      state.currentQuestionIndex = 0;
      state.answers = {};
      state.flagged = {};
      const durationSeconds = durationMinutes * 60;
      const now = Date.now();
      state.deadline = now + durationSeconds * 1000;
      state.timeRemainingSeconds = durationSeconds;
      state.startTime = new Date(now);
      state.isSubmitted = false;

      // Unique attempt identity binding
      state.attemptId = `ATTEMPT_${regNumber.toUpperCase()}_${studentClass}_${department}_P${paperNumber}_${now}_${Math.random().toString(36).substring(2, 8)}`;

      // Save initial active session to localStorage
      saveActiveSession();

      // Request browser fullscreen on user start gesture truthfully
      if (typeof document !== 'undefined' && document.documentElement.requestFullscreen) {
        document.documentElement.requestFullscreen().then(() => {
          if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.recordFullscreenState === 'function') {
            window.CBT_ANTI_CHEAT.recordFullscreenState('entered', true, true);
          } else if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.setFullscreenEnforced === 'function') {
            window.CBT_ANTI_CHEAT.setFullscreenEnforced(true);
          }
        }).catch(err => {
          console.warn('Fullscreen request declined or unavailable:', err);
          if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.recordFullscreenState === 'function') {
            window.CBT_ANTI_CHEAT.recordFullscreenState('denied', false, false);
          } else if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.setFullscreenEnforced === 'function') {
            window.CBT_ANTI_CHEAT.setFullscreenEnforced(false);
          }
        });
      } else {
        if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.recordFullscreenState === 'function') {
          window.CBT_ANTI_CHEAT.recordFullscreenState('unsupported', false, false);
        } else if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.setFullscreenEnforced === 'function') {
          window.CBT_ANTI_CHEAT.setFullscreenEnforced(false);
        }
      }

      // Launch Examination Interface
      launchExamInterface();

    } catch (err) {
      showLoginError('Failed to prepare examination: ' + err.message);
      console.error(err);
    }
  }

  // Launch Examination Interface
  function launchExamInterface() {
    if (el.portalGateScreen) {
      el.portalGateScreen.classList.add('hidden');
    }
    el.loginScreen.classList.add('hidden');
    el.resultScreen.classList.add('hidden');
    el.cbtScreen.classList.remove('hidden');

    // Populate Meta Bar (using safe textContent)
    el.dispStudentName.textContent = state.candidate.fullName.toUpperCase();
    el.dispRegNum.textContent = state.candidate.regNumber.toUpperCase();
    el.dispPaperTitle.textContent = `${state.candidate.department} - PAPER ${state.candidate.paperNumber} (${state.examPaper.paper.title})`;

    // Render Subject Section Tabs
    renderSubjectTabs();

    // Render Active Question
    renderActiveQuestion();

    // Update Overall Progress & Matrix
    updateOverallProgress();
    renderMatrixConsole();

    // Start Sticky Countdown Timer
    startTimer();

    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  // Active Session Persistence (localStorage)
  function saveActiveSession() {
    if (state.isSubmitted || !state.examPaper) return;
    try {
      const payload = {
        attemptId: state.attemptId,
        candidate: state.candidate,
        examPaper: state.examPaper,
        currentSectionIndex: state.currentSectionIndex,
        currentQuestionIndex: state.currentQuestionIndex,
        answers: state.answers,
        flagged: state.flagged,
        deadline: state.deadline,
        timeRemainingSeconds: state.timeRemainingSeconds,
        startTime: state.startTime ? state.startTime.toISOString() : null,
        lastSaved: new Date().toISOString()
      };
      localStorage.setItem(STORAGE_ACTIVE_KEY, JSON.stringify(payload));
    } catch (e) {
      console.warn('Could not save active session to localStorage:', e);
    }
  }

  function clearActiveSession() {
    try {
      localStorage.removeItem(STORAGE_ACTIVE_KEY);
    } catch (e) {
      console.warn('Could not clear active session from localStorage:', e);
    }
  }

  // Check for interrupted attempt on initial load
  function checkForInterruptedAttempt() {
    try {
      const raw = localStorage.getItem(STORAGE_ACTIVE_KEY);
      if (!raw) return;
      const session = JSON.parse(raw);
      if (!session || !session.candidate || !session.examPaper) {
        clearActiveSession();
        return;
      }

      // Check if this attempt was already submitted earlier
      const locked = isAttemptLocked(
        session.candidate.regNumber,
        session.candidate.class,
        session.candidate.department,
        session.candidate.paperNumber
      );
      if (locked) {
        clearActiveSession();
        return;
      }

      // 2. Build complete attempt identity
      const attemptContext = {
        attemptId: session.attemptId || null,
        regNumber: session.candidate.regNumber,
        class: session.candidate.class,
        department: session.candidate.department,
        paperNumber: session.candidate.paperNumber,
        paperTitle: (session.examPaper && session.examPaper.paper) ? session.examPaper.paper.title : ''
      };

      // 3. Hydrate matching security record BEFORE any auto-submission decision
      let securityStatus = { hydrated: false, isLocked: false };
      if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.hydrateSecurityState === 'function') {
        securityStatus = window.CBT_ANTI_CHEAT.hydrateSecurityState(attemptContext, { renderOverlay: false });
      }

      // 4. Calculate remaining seconds from absolute deadline
      let remainingSeconds = 0;
      if (session.deadline) {
        remainingSeconds = Math.max(0, Math.ceil((session.deadline - Date.now()) / 1000));
      } else if (session.timeRemainingSeconds) {
        remainingSeconds = session.timeRemainingSeconds;
      }

      // 5. If expired, auto-submit immediately using hydrated security summary
      // 6. Do not require invigilator PIN after deadline expired
      // 7. Remove active lock after completed attempt and security summary safely recorded
      if (remainingSeconds <= 0) {
        console.warn('Interrupted session deadline has expired. Auto-submitting saved answers with hydrated security history.');
        state.attemptId = session.attemptId || null;
        state.candidate = session.candidate;
        state.examPaper = session.examPaper;
        state.currentSectionIndex = session.currentSectionIndex || 0;
        state.currentQuestionIndex = session.currentQuestionIndex || 0;
        state.answers = session.answers || {};
        state.flagged = session.flagged || {};
        state.timeRemainingSeconds = 0;
        state.deadline = session.deadline || Date.now();
        state.startTime = session.startTime ? new Date(session.startTime) : new Date();
        state.isSubmitted = false;

        submitExamination(true);
        return;
      }

      // If active and locked, restore session immediately under active security lock
      if (securityStatus.isLocked) {
        // Restore session immediately under active security lock.
        // Standard resume modal MUST NOT bypass invigilator security authorization!
        state.attemptId = session.attemptId || null;
        state.candidate = session.candidate;
        state.examPaper = session.examPaper;
        state.currentSectionIndex = session.currentSectionIndex || 0;
        state.currentQuestionIndex = session.currentQuestionIndex || 0;
        state.answers = session.answers || {};
        state.flagged = session.flagged || {};
        state.deadline = session.deadline || Date.now();
        state.timeRemainingSeconds = remainingSeconds;
        state.startTime = session.startTime ? new Date(session.startTime) : new Date();
        state.isSubmitted = false;

        launchExamInterface();
        if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.showActiveOverlay === 'function') {
          window.CBT_ANTI_CHEAT.showActiveOverlay();
        }
        return;
      }

      // Populate Resume Dialog (without Discard button)
      session.timeRemainingSeconds = remainingSeconds;
      const cand = session.candidate;
      const paper = session.examPaper.paper;
      const answeredCount = Object.keys(session.answers || {}).length;
      const totalQ = session.examPaper.totalQuestions || 60;
      const minsRem = Math.floor(remainingSeconds / 60);
      const secsRem = remainingSeconds % 60;
      const timeFmt = `${minsRem}m ${secsRem < 10 ? '0' : ''}${secsRem}s`;

      el.resumeModalContent.innerHTML = `
        <div class="stat-box warning" style="margin-bottom: 14px;">
          An interrupted in-progress examination session was detected on this workstation.
        </div>
        <table class="modal-breakdown-table" style="margin-bottom: 16px;">
          <tr><td><strong>Candidate:</strong></td><td>${escapeHtml(cand.fullName)} (${escapeHtml(cand.regNumber)})</td></tr>
          <tr><td><strong>Class & Department:</strong></td><td>${cand.class} • ${cand.department}</td></tr>
          <tr><td><strong>Paper:</strong></td><td>${escapeHtml(paper.title)}</td></tr>
          <tr><td><strong>Progress:</strong></td><td>${answeredCount} of ${totalQ} questions answered</td></tr>
          <tr><td><strong>Remaining Time:</strong></td><td><strong>${timeFmt}</strong></td></tr>
        </table>
        <p style="font-size: 0.88rem; color: var(--text-muted);">
          Click <strong>Resume Examination</strong> to continue answering with your saved responses.
        </p>
      `;

      if (el.portalGateScreen) {
        el.portalGateScreen.classList.add('hidden');
      }
      el.resumeModalOverlay.classList.remove('hidden');

    } catch (e) {
      console.warn('Error checking interrupted session:', e);
      clearActiveSession();
    }
  }

  function handleResumeAttempt() {
    try {
      const raw = localStorage.getItem(STORAGE_ACTIVE_KEY);
      if (!raw) return;
      const session = JSON.parse(raw);

      state.attemptId = session.attemptId || null;
      state.candidate = session.candidate;
      state.examPaper = session.examPaper;
      state.currentSectionIndex = session.currentSectionIndex || 0;
      state.currentQuestionIndex = session.currentQuestionIndex || 0;
      state.answers = session.answers || {};
      state.flagged = session.flagged || {};
      
      const now = Date.now();
      if (session.deadline) {
        state.deadline = session.deadline;
        state.timeRemainingSeconds = Math.max(0, Math.ceil((session.deadline - now) / 1000));
      } else {
        state.timeRemainingSeconds = session.timeRemainingSeconds || 0;
        state.deadline = now + state.timeRemainingSeconds * 1000;
      }

      if (state.timeRemainingSeconds <= 0) {
        el.resumeModalOverlay.classList.add('hidden');
        submitExamination(true);
        return;
      }

      state.startTime = session.startTime ? new Date(session.startTime) : new Date();
      state.isSubmitted = false;

      el.resumeModalOverlay.classList.add('hidden');
      launchExamInterface();

    } catch (e) {
      console.error('Failed to restore examination attempt:', e);
      clearActiveSession();
      el.resumeModalOverlay.classList.add('hidden');
    }
  }

  // Timer Countdown Controller
  function startTimer() {
    clearInterval(state.timerInterval);
    updateTimerDisplay();

    state.timerInterval = setInterval(() => {
      const now = Date.now();
      if (state.deadline) {
        state.timeRemainingSeconds = Math.max(0, Math.ceil((state.deadline - now) / 1000));
      } else {
        state.timeRemainingSeconds--;
      }

      // Periodic auto-save every 5 seconds
      if (state.timeRemainingSeconds % 5 === 0) {
        saveActiveSession();
      }

      if (state.timeRemainingSeconds <= 0) {
        clearInterval(state.timerInterval);
        state.timeRemainingSeconds = 0;
        updateTimerDisplay();
        // AUTO-SUBMIT ONLY on timer zero
        autoSubmitOnExpiry();
      } else {
        updateTimerDisplay();
      }
    }, 1000);
  }

  function updateTimerDisplay() {
    const totalSecs = Math.max(0, state.timeRemainingSeconds);
    const mins = Math.floor(totalSecs / 60);
    const secs = totalSecs % 60;
    el.timerDisplay.textContent = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;

    // Styling alert states
    if (totalSecs <= 60) {
      el.timerBox.classList.remove('timer-warning');
      el.timerBox.classList.add('timer-danger');
    } else if (totalSecs <= 300) {
      el.timerBox.classList.remove('timer-danger');
      el.timerBox.classList.add('timer-warning');
    } else {
      el.timerBox.classList.remove('timer-warning', 'timer-danger');
    }
  }

  function autoSubmitOnExpiry() {
    alert('Examination time has expired! Your paper will be submitted automatically.');
    submitExamination(true);
  }

  // Render Subject Section Tabs
  function renderSubjectTabs() {
    el.subjectTabsContainer.innerHTML = '';
    state.examPaper.sections.forEach((sec, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `subject-tab-btn ${idx === state.currentSectionIndex ? 'active' : ''}`;
      btn.setAttribute('role', 'tab');
      btn.setAttribute('aria-selected', idx === state.currentSectionIndex ? 'true' : 'false');
      btn.setAttribute('aria-controls', `section-tabpanel-${idx}`);

      // Count answered questions in this subject section
      const answeredInSec = sec.questions.filter(q => state.answers[q.id]).length;
      btn.innerHTML = `
        <span>${escapeHtml(sec.subject)}</span>
        <span class="tab-badge" id="tab-badge-${idx}">${answeredInSec}/${sec.questions.length}</span>
      `;

      btn.addEventListener('click', () => switchSubjectSection(idx));
      el.subjectTabsContainer.appendChild(btn);
    });
  }

  function switchSubjectSection(sectionIdx) {
    if (sectionIdx === state.currentSectionIndex) return;
    state.currentSectionIndex = sectionIdx;
    state.currentQuestionIndex = 0;

    // Update active tab styles
    const tabs = el.subjectTabsContainer.querySelectorAll('.subject-tab-btn');
    tabs.forEach((tab, i) => {
      if (i === sectionIdx) {
        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');
      } else {
        tab.classList.remove('active');
        tab.setAttribute('aria-selected', 'false');
      }
    });

    renderActiveQuestion();
    renderMatrixConsole();
    saveActiveSession();
  }

  // Question Rendering
  function getCurrentSection() {
    return state.examPaper.sections[state.currentSectionIndex];
  }

  function getCurrentQuestion() {
    const sec = getCurrentSection();
    return sec ? sec.questions[state.currentQuestionIndex] : null;
  }

  function renderActiveQuestion() {
    const q = getCurrentQuestion();
    const sec = getCurrentSection();
    if (!q || !sec) return;

    el.sectionTitle.textContent = sec.subject;
    el.questionNumberBadge.textContent = `Question ${q.overallIndex} of ${state.examPaper.totalQuestions} (Sec: ${state.currentQuestionIndex + 1}/${sec.questions.length})`;
    el.curriculumTopicBadge.textContent = `Topic: ${q.exact_source_topic}`;
    el.curriculumTopicBadge.title = `${q.subject} - Week ${q.source_week}: ${q.exact_source_topic}`;

    // Clean question body using textContent
    el.questionBody.textContent = q.question_text;

    // Options List
    el.optionsList.innerHTML = '';
    const currentAnswer = state.answers[q.id];

    ['A', 'B', 'C', 'D'].forEach(letter => {
      const optText = q.options[letter];
      if (optText === undefined) return;

      const li = document.createElement('li');
      li.className = `option-item ${currentAnswer === letter ? 'selected' : ''}`;
      li.setAttribute('role', 'radio');
      li.setAttribute('aria-checked', currentAnswer === letter ? 'true' : 'false');
      li.setAttribute('tabindex', '0');

      li.innerHTML = `
        <div class="option-letter" aria-hidden="true">${letter}</div>
        <div class="option-text">${escapeHtml(optText)}</div>
      `;

      li.addEventListener('click', () => selectOption(q.id, letter));
      li.addEventListener('keydown', (e) => {
        if (e.key === ' ' || e.key === 'Enter') {
          e.preventDefault();
          selectOption(q.id, letter);
        }
      });

      el.optionsList.appendChild(li);
    });

    // Update Flag Button state
    if (state.flagged[q.id]) {
      el.flagBtn.innerHTML = '★ Flagged for Review';
      el.flagBtn.classList.add('btn-primary');
      el.flagBtn.classList.remove('btn-outline');
    } else {
      el.flagBtn.innerHTML = '☆ Flag for Review';
      el.flagBtn.classList.remove('btn-primary');
      el.flagBtn.classList.add('btn-outline');
    }

    // Update Navigation Buttons disabled state
    el.prevBtn.disabled = (state.currentSectionIndex === 0 && state.currentQuestionIndex === 0);
    const isLastSection = (state.currentSectionIndex === state.examPaper.sections.length - 1);
    const isLastQuestion = (state.currentQuestionIndex === sec.questions.length - 1);
    el.nextBtn.textContent = (isLastSection && isLastQuestion) ? 'Review / Submit ►' : 'Next ►';
  }

  // Answer & Flag Actions
  function selectOption(questionId, letter) {
    state.answers[questionId] = letter;
    renderActiveQuestion();
    updateOverallProgress();
    renderMatrixConsole();
    updateTabBadges();
    saveActiveSession();
  }

  function clearCurrentAnswer() {
    const q = getCurrentQuestion();
    if (!q) return;
    delete state.answers[q.id];
    renderActiveQuestion();
    updateOverallProgress();
    renderMatrixConsole();
    updateTabBadges();
    saveActiveSession();
  }

  function toggleFlagCurrent() {
    const q = getCurrentQuestion();
    if (!q) return;
    if (state.flagged[q.id]) {
      delete state.flagged[q.id];
    } else {
      state.flagged[q.id] = true;
    }
    renderActiveQuestion();
    renderMatrixConsole();
    saveActiveSession();
  }

  function navigateQuestion(delta) {
    const sec = getCurrentSection();
    if (!sec) return;

    let newQIdx = state.currentQuestionIndex + delta;

    if (newQIdx >= 0 && newQIdx < sec.questions.length) {
      state.currentQuestionIndex = newQIdx;
      renderActiveQuestion();
      renderMatrixConsole();
      saveActiveSession();
      return;
    }

    // Boundary cross to previous section
    if (newQIdx < 0) {
      if (state.currentSectionIndex > 0) {
        state.currentSectionIndex--;
        const prevSec = getCurrentSection();
        state.currentQuestionIndex = prevSec.questions.length - 1;
        renderSubjectTabs();
        renderActiveQuestion();
        renderMatrixConsole();
        saveActiveSession();
      }
      return;
    }

    // Boundary cross to next section
    if (newQIdx >= sec.questions.length) {
      if (state.currentSectionIndex < state.examPaper.sections.length - 1) {
        state.currentSectionIndex++;
        state.currentQuestionIndex = 0;
        renderSubjectTabs();
        renderActiveQuestion();
        renderMatrixConsole();
        saveActiveSession();
      } else {
        // Last question of paper -> open submission confirmation
        openSubmissionModal();
      }
    }
  }

  function jumpToQuestion(sectionIdx, questionIdx) {
    if (sectionIdx !== state.currentSectionIndex) {
      state.currentSectionIndex = sectionIdx;
      renderSubjectTabs();
    }
    state.currentQuestionIndex = questionIdx;
    renderActiveQuestion();
    renderMatrixConsole();
    saveActiveSession();
  }

  // Question Matrix Console
  function renderMatrixConsole() {
    el.matrixContainer.innerHTML = '';
    const sec = getCurrentSection();
    if (!sec) return;

    sec.questions.forEach((q, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'matrix-btn';
      btn.textContent = q.overallIndex;
      btn.setAttribute('aria-label', `Question ${q.overallIndex}`);

      const isAnswered = Boolean(state.answers[q.id]);
      const isFlagged = Boolean(state.flagged[q.id]);
      const isCurrent = (idx === state.currentQuestionIndex);

      if (isCurrent) btn.classList.add('current');
      if (isAnswered) btn.classList.add('answered');
      if (isFlagged) btn.classList.add('flagged');

      btn.addEventListener('click', () => jumpToQuestion(state.currentSectionIndex, idx));
      el.matrixContainer.appendChild(btn);
    });
  }

  function updateTabBadges() {
    state.examPaper.sections.forEach((sec, idx) => {
      const badge = document.getElementById(`tab-badge-${idx}`);
      if (badge) {
        const answeredInSec = sec.questions.filter(q => state.answers[q.id]).length;
        badge.textContent = `${answeredInSec}/${sec.questions.length}`;
      }
    });
  }

  function updateOverallProgress() {
    const totalQ = state.examPaper.totalQuestions;
    const answeredCount = Object.keys(state.answers).length;
    const pct = totalQ > 0 ? Math.round((answeredCount / totalQ) * 100) : 0;

    el.progressText.textContent = `${answeredCount} of ${totalQ} Answered (${pct}%)`;
    el.overallProgressBar.style.width = `${pct}%`;
  }

  // Submission Workflow
  function openSubmissionModal() {
    const totalQ = state.examPaper.totalQuestions;
    const answeredCount = Object.keys(state.answers).length;
    const unansweredCount = totalQ - answeredCount;
    const flaggedCount = Object.keys(state.flagged).length;

    let summaryHtml = `
      <div class="summary-stats-grid">
        <div class="stat-box"><strong>Total Questions:</strong> ${totalQ}</div>
        <div class="stat-box success"><strong>Answered:</strong> ${answeredCount}</div>
        <div class="stat-box danger"><strong>Unanswered:</strong> ${unansweredCount}</div>
        <div class="stat-box warning"><strong>Flagged:</strong> ${flaggedCount}</div>
      </div>
      <table class="modal-breakdown-table">
        <thead>
          <tr>
            <th>Subject Section</th>
            <th class="text-center">Questions</th>
            <th class="text-center">Answered</th>
            <th class="text-center">Status</th>
          </tr>
        </thead>
        <tbody>
    `;

    state.examPaper.sections.forEach(sec => {
      const secAnswered = sec.questions.filter(q => state.answers[q.id]).length;
      const complete = secAnswered === sec.questions.length;
      summaryHtml += `
        <tr>
          <td>${escapeHtml(sec.subject)}</td>
          <td class="text-center">${sec.questions.length}</td>
          <td class="text-center">${secAnswered}</td>
          <td class="text-center ${complete ? 'text-success' : 'text-danger'}">
            ${complete ? '✓ Completed' : `${sec.questions.length - secAnswered} Unanswered`}
          </td>
        </tr>
      `;
    });

    summaryHtml += `</tbody></table>`;

    if (unansweredCount > 0) {
      summaryHtml += `<div class="alert-error" style="margin-top: 16px;">
        <strong>Warning:</strong> You have <strong>${unansweredCount} unanswered question(s)</strong> remaining. Are you sure you wish to submit your examination paper now?
      </div>`;
    } else {
      summaryHtml += `<div class="stat-box success" style="margin-top: 16px;">
        ✓ All ${totalQ} questions have been answered. You may proceed to submit your paper for grading.
      </div>`;
    }

    el.modalContent.innerHTML = summaryHtml;
    el.modalOverlay.classList.remove('hidden');
  }

  function closeSubmissionModal() {
    el.modalOverlay.classList.add('hidden');
  }

  // Final Examination Submission & Grading
  function submitExamination(isAutoSubmit = false) {
    closeSubmissionModal();
    clearInterval(state.timerInterval);
    state.isSubmitted = true;
    state.endTime = new Date();

    const elapsedSeconds = Math.round((state.endTime - state.startTime) / 1000);
    const elapsedMins = Math.floor(elapsedSeconds / 60);
    const elapsedSecsRem = elapsedSeconds % 60;
    const timeSpentFormatted = `${elapsedMins} minute(s), ${elapsedSecsRem} second(s)`;

    // Retrieve authoritative master bank for true answer grading
    const classBank = getBankForClass(state.candidate.class);

    // Calculate Scores across Sections
    let totalQuestions = 0;
    let totalCorrect = 0;
    const sectionResults = [];

    state.examPaper.sections.forEach(sec => {
      let secCorrect = 0;
      const bankSubjectPool = classBank[sec.subject] || [];

      sec.questions.forEach(q => {
        const studentChoice = state.answers[q.id];
        // Look up true answer text from the master class bank (supports shuffled option letters)
        const masterQ = bankSubjectPool.find(item => item.id === q.id);
        const selectedText = (studentChoice && q.options && q.options[studentChoice])
          ? String(q.options[studentChoice]).trim()
          : null;
        const authenticText = (masterQ && masterQ.options && masterQ.correct_option && masterQ.options[masterQ.correct_option])
          ? String(masterQ.options[masterQ.correct_option]).trim()
          : null;

        if (selectedText && authenticText && selectedText === authenticText) {
          secCorrect++;
        }
      });

      const secTotal = sec.questions.length;
      const secPct = secTotal > 0 ? Math.round((secCorrect / secTotal) * 100) : 0;
      const gradeObj = calculateGrade(secPct);

      totalQuestions += secTotal;
      totalCorrect += secCorrect;

      sectionResults.push({
        subject: sec.subject,
        totalQuestions: secTotal,
        correctCount: secCorrect,
        percentage: secPct,
        grade: gradeObj.grade,
        remark: gradeObj.remark
      });
    });

    const overallPct = totalQuestions > 0 ? Math.round((totalCorrect / totalQuestions) * 100) : 0;
    const overallGrade = calculateGrade(overallPct);

    // 1. Capture immutable security summary
    const securitySummary = (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.getSecuritySummary === 'function')
      ? window.CBT_ANTI_CHEAT.getSecuritySummary()
      : { totalViolations: 0, totalFailedPinAttempts: 0, auditLog: [] };

    // 2. Save that summary with the completed attempt
    recordCompletedAttempt({
      candidate: state.candidate,
      attemptId: state.attemptId,
      totalCorrect,
      totalQuestions,
      overallPct,
      overallGrade,
      securitySummary
    });

    // 3. Clear active overlay and persistent active-lock record
    if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.clearPersistentActiveLock === 'function') {
      window.CBT_ANTI_CHEAT.clearPersistentActiveLock();
    } else if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.clearLock === 'function') {
      window.CBT_ANTI_CHEAT.clearLock();
    }
    if (el.securityOverlay) {
      el.securityOverlay.classList.add('hidden');
    }
    if (typeof document !== 'undefined') {
      document.body.classList.remove('exam-security-locked');
    }

    // 4. Fully reset in-memory security state only after summary is safely recorded
    if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.resetSecurityForNewAttempt === 'function') {
      window.CBT_ANTI_CHEAT.resetSecurityForNewAttempt();
    }

    // 5. Remove active in-progress session
    clearActiveSession();

    // Transition to Result Screen
    if (el.portalGateScreen) {
      el.portalGateScreen.classList.add('hidden');
    }
    el.loginScreen.classList.add('hidden');
    el.cbtScreen.classList.add('hidden');
    el.resultScreen.classList.remove('hidden');

    // Populate Statement of Result (Safe textContent)
    el.resStudentName.textContent = state.candidate.fullName.toUpperCase();
    el.resRegNum.textContent = state.candidate.regNumber.toUpperCase();
    el.resDeptClass.textContent = `${state.candidate.department} | ${state.candidate.class}`;
    el.resPaperTitle.textContent = state.examPaper.paper.title;
    el.resTimestamp.textContent = state.endTime.toLocaleString('en-NG', { dateStyle: 'full', timeStyle: 'medium' });
    el.resTimeTaken.textContent = timeSpentFormatted;

    // Render Security & Focus Audit
    if (el.resSecurityAudit) {
      if (!securitySummary || securitySummary.totalViolations === 0) {
        el.resSecurityAudit.innerHTML = '<span style="color: var(--success); font-weight: 700;">Verified (0 Focus Incidents)</span>';
      } else {
        el.resSecurityAudit.innerHTML = `<span style="color: #b91c1c; font-weight: 700;">${securitySummary.totalViolations} Focus Incident(s) Logged</span> (${securitySummary.totalFailedPinAttempts} Failed PIN Attempts)`;
      }
    }

    // Render Table
    el.resultTableBody.innerHTML = '';
    sectionResults.forEach(res => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><strong>${escapeHtml(res.subject)}</strong></td>
        <td class="text-center">${res.totalQuestions}</td>
        <td class="text-center"><strong>${res.correctCount} / ${res.totalQuestions}</strong></td>
        <td class="text-center">${res.percentage}%</td>
        <td class="text-center"><span class="grade-badge ${getGradeClass(res.grade)}">${res.grade}</span></td>
        <td class="text-center">${res.remark}</td>
      `;
      el.resultTableBody.appendChild(tr);
    });

    // Overall Score Box
    el.overallScoreBox.innerHTML = `
      <div class="overall-score-title">Cumulative Performance Rating</div>
      <div class="overall-score-value">${totalCorrect} / ${totalQuestions} (${overallPct}%)</div>
      <div class="overall-grade-pill ${getGradeClass(overallGrade.grade)}">Grade: ${overallGrade.grade} (${overallGrade.remark})</div>
    `;

    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function getGradeClass(grade) {
    if (grade.startsWith('A')) return 'grade-a';
    if (grade.startsWith('B')) return 'grade-b';
    if (grade.startsWith('C')) return 'grade-c';
    if (grade.startsWith('D') || grade.startsWith('E')) return 'grade-de';
    return 'grade-f';
  }

  function resetNewExam() {
    state.attemptId = null;
    state.examPaper = null;
    state.answers = {};
    state.flagged = {};
    state.isSubmitted = false;
    clearInterval(state.timerInterval);

    if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.resetSecurityForNewAttempt === 'function') {
      window.CBT_ANTI_CHEAT.resetSecurityForNewAttempt();
    } else if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.clearLock === 'function') {
      window.CBT_ANTI_CHEAT.clearLock();
    }
    if (el.securityOverlay) {
      el.securityOverlay.classList.add('hidden');
    }
    if (typeof document !== 'undefined') {
      document.body.classList.remove('exam-security-locked');
    }

    el.studentNameInput.value = '';
    el.regNumberInput.value = '';
    showLoginError(null);
    checkLockStatus();

    // Re-lock portal access gate so next session requires supervisor PIN
    showPortalGate();

    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  // Keyboard Navigation
  function handleKeyboardShortcuts(e) {
    if (el.cbtScreen.classList.contains('hidden')) return;
    if (!el.modalOverlay.classList.contains('hidden') || !el.resumeModalOverlay.classList.contains('hidden')) return;
    if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.isLocked === 'function' && window.CBT_ANTI_CHEAT.isLocked()) return;

    const targetTag = (e.target.tagName || '').toUpperCase();
    if (targetTag === 'INPUT' || targetTag === 'TEXTAREA' || targetTag === 'SELECT') return;

    const key = e.key.toUpperCase();
    const q = getCurrentQuestion();
    if (!q) return;

    if (['A', 'B', 'C', 'D'].includes(key)) {
      e.preventDefault();
      selectOption(q.id, key);
    } else if (e.key === 'ArrowRight' || key === 'N') {
      e.preventDefault();
      navigateQuestion(1);
    } else if (e.key === 'ArrowLeft' || key === 'P') {
      e.preventDefault();
      navigateQuestion(-1);
    } else if (key === 'F') {
      e.preventDefault();
      toggleFlagCurrent();
    }
  }

  // HTML Entity Escaper for Safe Rendering
  function escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // Application Initialization
  function init() {
    initDOMElements();

    // Bind Supervisor Startup Portal Gate
    if (el.portalGateForm) {
      el.portalGateForm.addEventListener('submit', handlePortalGateUnlock);
    }
    if (el.portalGateUnlockBtn) {
      el.portalGateUnlockBtn.addEventListener('click', handlePortalGateUnlock);
    }
    if (el.portalGatePinInput) {
      el.portalGatePinInput.addEventListener('input', () => {
        el.portalGatePinInput.value = el.portalGatePinInput.value.replace(/\D/g, '').slice(0, 4);
      });
    }

    el.departmentSelect.addEventListener('change', updatePaperOptions);
    el.classSelect.addEventListener('change', updatePaperDescription);
    el.paperSelect.addEventListener('change', updatePaperDescription);
    el.regNumberInput.addEventListener('input', checkLockStatus);
    updatePaperOptions();

    el.startBtn.addEventListener('click', handleStartExam);
    el.prevBtn.addEventListener('click', () => navigateQuestion(-1));
    el.nextBtn.addEventListener('click', () => navigateQuestion(1));
    el.clearBtn.addEventListener('click', clearCurrentAnswer);
    el.flagBtn.addEventListener('click', toggleFlagCurrent);
    el.submitExamBtn.addEventListener('click', openSubmissionModal);

    el.modalCancelBtn.addEventListener('click', closeSubmissionModal);
    el.modalConfirmBtn.addEventListener('click', () => submitExamination(false));

    el.resumeConfirmBtn.addEventListener('click', handleResumeAttempt);

    el.printResultBtn.addEventListener('click', () => window.print());
    el.newExamBtn.addEventListener('click', resetNewExam);

    document.addEventListener('keydown', handleKeyboardShortcuts);

    // Initialize Native Anti-Cheat Security Subsystem
    if (window.CBT_ANTI_CHEAT && typeof window.CBT_ANTI_CHEAT.init === 'function') {
      window.CBT_ANTI_CHEAT.init({
        isExamActive: () => !state.isSubmitted && state.examPaper !== null && el.cbtScreen && !el.cbtScreen.classList.contains('hidden'),
        closeSubmissionModal: () => {
          if (el.modalOverlay && !el.modalOverlay.classList.contains('hidden')) {
            el.modalOverlay.classList.add('hidden');
          }
        },
        getCandidateContext: () => ({
          attemptId: state.attemptId,
          regNumber: state.candidate.regNumber,
          class: state.candidate.class,
          department: state.candidate.department,
          paperNumber: state.candidate.paperNumber,
          paperTitle: state.examPaper ? state.examPaper.paper.title : ''
        })
      });
    }

    // Check for unfinished attempt
    checkForInterruptedAttempt();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
