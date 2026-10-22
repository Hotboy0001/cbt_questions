/**
 * STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
 * Native Anti-Cheat Focus-Loss Suspension & Invigilator Authorization System
 * 
 * Monitored Events:
 * - window.blur (window loses focus)
 * - document.visibilitychange (document becomes hidden / tab switched / browser minimized)
 * - window.pagehide (page is hidden or transitioned away)
 * - document.fullscreenchange (candidate exits fullscreen mode when fullscreen was enforced)
 * 
 * Invigilator Authorization PIN:
 * - Current 24-hour time in HHMM format (e.g. 1405 at 2:05 PM)
 * - Current 12-hour time in HHMM format (e.g. 0205 at 2:05 PM)
 * - 1-minute rollover grace allowance (previous minute accepted)
 * - Leading zeroes strictly preserved
 * 
 * Security Isolation:
 * - Minimal, non-sensitive lock record persisted in localStorage
 * - Zero question texts, correct options, keys, or PINs are stored
 * - Explicit attempt ID and candidate identity binding
 * - Clean separation between incident unlocking, storage clearing, and attempt reset
 */

(function () {
  'use strict';

  const STORAGE_LOCK_KEY = 'SHIS_CBT_SECURITY_LOCK';
  const COALESCE_INTERVAL_MS = 400; // Coalesce rapid duplicate browser events

  // Module configuration
  let config = {
    isExamActive: () => false,
    closeSubmissionModal: () => {},
    getCandidateContext: () => ({}),
    onLocked: () => {},
    onUnlocked: () => {}
  };

  let elements = {};
  let fullscreenWasEnteredForAttempt = false;
  let fullscreenCurrentlyActive = false;
  let fullscreenReentryRequired = false;
  let fullscreenStatus = 'unsupported'; // 'entered' | 'denied' | 'unsupported' | 'exited' | 'reentry_failed' | 'none'
  let lastReentryPromise = null;
  let isUnlockingTransition = false;
  let lastTriggerTimestamp = 0;

  // In-memory security model
  const securityState = {
    attemptId: null,
    isLocked: false,
    violationCount: 0,
    failedPinAttempts: 0,
    lastViolationReason: null,
    lastViolationTimestamp: null,
    auditLog: []
  };

  /**
   * Generates candidate valid 4-digit PINs for a given Date object.
   * Produces both 24-hour (HHMM) and 12-hour (HHMM) formats with leading zeroes.
   */
  function getCandidatePinsForDate(date) {
    const pins = new Set();
    const h24 = date.getHours();
    const m = date.getMinutes();
    const mStr = String(m).padStart(2, '0');

    // 24-hour format: 00..23 -> HHMM
    const pin24 = String(h24).padStart(2, '0') + mStr;
    pins.add(pin24);

    // 12-hour format: 1..12 -> HHMM
    let h12 = h24 % 12;
    if (h12 === 0) h12 = 12;
    const pin12 = String(h12).padStart(2, '0') + mStr;
    pins.add(pin12);

    return Array.from(pins);
  }

  /**
   * Computes authoritative list of valid invigilator PINs for current time,
   * including the immediately preceding minute as a rollover allowance.
   */
  function getValidPins(currentDate = new Date()) {
    const currentPins = getCandidatePinsForDate(currentDate);
    const prevMinuteDate = new Date(currentDate.getTime() - 60000);
    const prevPins = getCandidatePinsForDate(prevMinuteDate);

    const all = new Set([...currentPins, ...prevPins]);
    return Array.from(all);
  }

  /**
   * Verifies whether an entered PIN string is valid for the given timestamp.
   */
  function verifyPin(inputPin, currentDate = new Date()) {
    if (typeof inputPin !== 'string') return false;
    const clean = inputPin.trim();
    if (!/^\d{4}$/.test(clean)) return false;

    const validPins = getValidPins(currentDate);
    return validPins.includes(clean);
  }

  /**
   * Reads persistent lock record from localStorage.
   */
  function getStoredLockRecord() {
    try {
      if (typeof localStorage === 'undefined') return null;
      const raw = localStorage.getItem(STORAGE_LOCK_KEY);
      if (!raw) return null;
      return JSON.parse(raw);
    } catch (e) {
      console.warn('Could not read security lock record from localStorage:', e);
      return null;
    }
  }

  /**
   * Persists security lock record to localStorage.
   * Strictly records non-sensitive metadata only (no PINs, no answers, no explanations).
   */
  function persistLockRecord(record) {
    try {
      if (typeof localStorage === 'undefined') return;
      localStorage.setItem(STORAGE_LOCK_KEY, JSON.stringify(record));
    } catch (e) {
      console.warn('Could not save security lock record to localStorage:', e);
    }
  }

  /**
   * Evaluates whether a persistent security record strictly belongs to the given candidate attempt.
   */
  function matchesAttempt(record, context) {
    if (!record || !context) return false;

    // 1. Attempt ID: If present on either record or context, they must match exactly
    if (record.attemptId || context.attemptId) {
      if (record.attemptId !== context.attemptId) {
        return false;
      }
    }

    // 2. Candidate Registration Number (case-insensitive)
    const recReg = (record.regNumber || '').toUpperCase().trim();
    const ctxReg = (context.regNumber || '').toUpperCase().trim();
    if (!recReg || !ctxReg || recReg !== ctxReg) return false;

    // 3. Class (exact match)
    const recClass = String(record.class || '').trim();
    const ctxClass = String(context.class || '').trim();
    if (!recClass || !ctxClass || recClass !== ctxClass) return false;

    // 4. Department (exact match)
    const recDept = String(record.department || '').trim();
    const ctxDept = String(context.department || '').trim();
    if (!recDept || !ctxDept || recDept !== ctxDept) return false;

    // 5. Paper Number (exact match)
    const recPaper = Number(record.paperNumber || 0);
    const ctxPaper = Number(context.paperNumber || 0);
    if (!recPaper || !ctxPaper || recPaper !== ctxPaper) return false;

    return true;
  }

  /**
   * Maps technical trigger reason to human-readable invigilator log message.
   */
  function formatReason(reason) {
    switch (reason) {
      case 'blur':
        return 'Window Lost Focus (Candidate clicked outside examination window)';
      case 'visibility_hidden':
        return 'Tab Switch or Browser Minimized';
      case 'page_hide':
        return 'Page Concealed or Navigated Away';
      case 'fullscreen_exit':
        return 'Exited Fullscreen Examination Mode';
      default:
        return 'Focus or Viewport Transition';
    }
  }

  /**
   * Idempotent trigger to lock examination session.
   * Coalesces duplicate browser events occurring within COALESCE_INTERVAL_MS.
   */
  function triggerLock(reason) {
    const now = Date.now();

    // 1. Must be actively in an exam
    if (!config.isExamActive()) return false;

    // 2. Do not re-trigger during active unlock transition
    if (isUnlockingTransition) return false;

    // 3. If already locked, ignore subsequent events
    if (securityState.isLocked) return false;

    // 4. Coalesce rapid cascade events (e.g. blur followed immediately by visibilitychange)
    if (now - lastTriggerTimestamp < COALESCE_INTERVAL_MS) return false;
    lastTriggerTimestamp = now;

    // 5. Update in-memory security state
    securityState.isLocked = true;
    securityState.violationCount++;
    securityState.lastViolationReason = reason;
    securityState.lastViolationTimestamp = now;

    const logEntry = {
      seq: securityState.violationCount,
      timestamp: now,
      reason: reason,
      unlocked: false,
      failedAttempts: 0
    };
    securityState.auditLog.push(logEntry);

    // 6. Bind to active candidate context and attempt ID
    const cand = config.getCandidateContext() || {};
    if (cand.attemptId) {
      securityState.attemptId = cand.attemptId;
    } else if (!securityState.attemptId) {
      securityState.attemptId = 'ATTEMPT_' + now;
    }

    if (reason === 'fullscreen_exit') {
      recordFullscreenState('exited', false, false, true);
    }

    // 7. Persist minimal security record to localStorage IMMEDIATELY before UI work
    const lockPayload = {
      attemptId: securityState.attemptId,
      regNumber: cand.regNumber || '',
      class: cand.class || '',
      department: cand.department || '',
      paperNumber: cand.paperNumber || 1,
      paperTitle: cand.paperTitle || '',
      isLocked: true,
      violationCount: securityState.violationCount,
      lastViolationReason: reason,
      lastViolationTimestamp: now,
      fullscreenActive: fullscreenCurrentlyActive,
      fullscreenCurrentlyActive: fullscreenCurrentlyActive,
      fullscreenEntered: fullscreenWasEnteredForAttempt,
      fullscreenWasEnteredForAttempt: fullscreenWasEnteredForAttempt,
      fullscreenReentryRequired: fullscreenReentryRequired,
      fullscreenStatus: fullscreenStatus,
      failedPinAttempts: securityState.failedPinAttempts,
      auditLog: securityState.auditLog
    };
    persistLockRecord(lockPayload);

    // 8. Close or cancel submission modal if it was open (REMOVES SUBMISSION-MODAL BYPASS)
    if (typeof config.closeSubmissionModal === 'function') {
      config.closeSubmissionModal();
    }

    // 9. Render Lock UI and suspend interactions
    renderOverlay(reason, now);

    // 10. Notify host application
    if (typeof config.onLocked === 'function') {
      config.onLocked(lockPayload);
    }

    return true;
  }

  /**
   * Renders the security lock overlay, shielding all exam content underneath.
   */
  function renderOverlay(reason, timestamp) {
    if (typeof document === 'undefined') return;

    // Add shield class to document body
    document.body.classList.add('exam-security-locked');

    if (elements.overlay) {
      elements.overlay.classList.remove('hidden');
    }

    if (elements.violationMeta) {
      const dateStr = new Date(timestamp).toLocaleTimeString('en-NG', { hour12: true });
      elements.violationMeta.innerHTML = `
        <div><strong>Violation #${securityState.violationCount}:</strong> ${formatReason(reason)}</div>
        <div><strong>Logged At:</strong> ${dateStr}</div>
        <div><strong>Status:</strong> Awaiting invigilator authorization</div>
      `;
    }

    if (elements.errorMsg) {
      elements.errorMsg.classList.add('hidden');
    }

    if (elements.pinInput) {
      elements.pinInput.value = '';
      setTimeout(() => {
        elements.pinInput.focus();
      }, 50);
    }
  }

  /**
   * Unlocks the active security incident using an invigilator PIN.
   * Removes overlay, marks current incident authorized, and preserves violation history.
   */
  function unlockCurrentIncident(inputPin, testDate = null) {
    const evalDate = testDate || new Date();
    const isValid = verifyPin(inputPin, evalDate);

    if (!isValid) {
      // Failed attempt
      securityState.failedPinAttempts++;
      if (securityState.auditLog.length > 0) {
        securityState.auditLog[securityState.auditLog.length - 1].failedAttempts++;
      }

      // Update storage without storing input string
      const currentRec = getStoredLockRecord();
      if (currentRec) {
        currentRec.failedPinAttempts = securityState.failedPinAttempts;
        currentRec.auditLog = securityState.auditLog;
        persistLockRecord(currentRec);
      }

      // Feedback on UI
      if (elements.errorMsg) {
        elements.errorMsg.textContent = 'Incorrect invigilator PIN. Please verify authorization with exam proctor.';
        elements.errorMsg.classList.remove('hidden');
      }

      if (elements.pinInput) {
        elements.pinInput.value = '';
        elements.pinInput.focus();
      }

      return false;
    }

    // Correct PIN: Authorized Unlock
    isUnlockingTransition = true;
    securityState.isLocked = false;

    if (securityState.auditLog.length > 0) {
      securityState.auditLog[securityState.auditLog.length - 1].unlocked = true;
    }

    // Update storage: mark unlocked while preserving violation history
    const currentRec = getStoredLockRecord();
    if (currentRec) {
      currentRec.isLocked = false;
      currentRec.auditLog = securityState.auditLog;
      persistLockRecord(currentRec);
    }

    // Hide overlay
    if (elements.overlay) {
      elements.overlay.classList.add('hidden');
    }
    if (typeof document !== 'undefined') {
      document.body.classList.remove('exam-security-locked');
    }

    if (elements.pinInput) {
      elements.pinInput.value = '';
    }
    if (elements.errorMsg) {
      elements.errorMsg.classList.add('hidden');
    }

    // Re-request fullscreen truthfully if previously entered or required and supported
    if ((fullscreenReentryRequired || fullscreenWasEnteredForAttempt) &&
        typeof document !== 'undefined' &&
        document.documentElement &&
        typeof document.documentElement.requestFullscreen === 'function') {
      if (!document.fullscreenElement) {
        let reentryPromise = null;
        try {
          const p = document.documentElement.requestFullscreen();
          if (p && typeof p.then === 'function') {
            lastReentryPromise = p.then(() => {
              recordFullscreenState('entered', true, true, false);
            }).catch(() => {
              // Fullscreen re-entry declined or blocked: record truthfully and do NOT claim active
              recordFullscreenState('reentry_failed', false, false, false);
            });
          } else {
            recordFullscreenState('entered', true, true, false);
            lastReentryPromise = Promise.resolve();
          }
        } catch (e) {
          recordFullscreenState('reentry_failed', false, false, false);
          lastReentryPromise = Promise.resolve();
        }
      } else {
        recordFullscreenState('entered', true, true, false);
      }
    }

    setTimeout(() => {
      isUnlockingTransition = false;
    }, 600);

    if (typeof config.onUnlocked === 'function') {
      config.onUnlocked({
        violationCount: securityState.violationCount,
        failedPinAttempts: securityState.failedPinAttempts,
        auditLog: securityState.auditLog
      });
    }

    return true;
  }

  /**
   * Removes only the stored active-lock flag when appropriate.
   */
  function clearPersistentActiveLock() {
    try {
      if (typeof localStorage !== 'undefined') {
        const record = getStoredLockRecord();
        if (record) {
          record.isLocked = false;
          persistLockRecord(record);
        }
      }
    } catch (e) {
      console.warn('Could not clear active lock flag:', e);
    }
    securityState.isLocked = false;
    hideActiveOverlay();
  }

  /**
   * Resets every in-memory security field, clears audit history, failed PIN counts,
   * timestamps, fullscreen flags, and removes persistent security storage.
   */
  function resetSecurityForNewAttempt() {
    securityState.attemptId = null;
    securityState.isLocked = false;
    securityState.violationCount = 0;
    securityState.failedPinAttempts = 0;
    securityState.lastViolationReason = null;
    securityState.lastViolationTimestamp = null;
    securityState.auditLog = [];

    fullscreenWasEnteredForAttempt = false;
    fullscreenCurrentlyActive = false;
    fullscreenReentryRequired = false;
    fullscreenStatus = 'none';
    lastReentryPromise = null;
    isUnlockingTransition = false;
    lastTriggerTimestamp = 0;

    try {
      if (typeof localStorage !== 'undefined') {
        localStorage.removeItem(STORAGE_LOCK_KEY);
      }
    } catch (e) {
      console.warn('Could not remove security lock storage:', e);
    }

    hideActiveOverlay();
    if (elements.errorMsg) {
      elements.errorMsg.classList.add('hidden');
    }
  }

  /**
   * Hydrates security state from persistent storage, verifying that it matches the active attempt.
   * If matched: hydrates in-memory violation history and counters, restoring overlay if isLocked === true and renderOverlay is true.
   * If mismatched: safely purges stale storage without contaminating the current attempt.
   */
  function hydrateSecurityState(attemptContext, options = {}) {
    const record = getStoredLockRecord();
    if (!record) {
      return { hydrated: false, isLocked: false };
    }

    // Validate that record matches active candidate attempt
    if (!matchesAttempt(record, attemptContext)) {
      console.warn('Stored security record does not match active candidate/attempt; purging stale record.');
      resetSecurityForNewAttempt();
      return { hydrated: false, isLocked: false, mismatched: true };
    }

    // Match verified: hydrate in-memory security state
    securityState.attemptId = record.attemptId || (attemptContext ? attemptContext.attemptId : null);
    securityState.isLocked = !!record.isLocked;
    securityState.violationCount = Number(record.violationCount || 0);
    securityState.failedPinAttempts = Number(record.failedPinAttempts || 0);
    securityState.lastViolationReason = record.lastViolationReason || null;
    securityState.lastViolationTimestamp = record.lastViolationTimestamp || null;
    securityState.auditLog = Array.isArray(record.auditLog) ? [...record.auditLog] : [];

    fullscreenWasEnteredForAttempt = !!(record.fullscreenWasEnteredForAttempt || record.fullscreenEntered);
    fullscreenCurrentlyActive = !!(record.fullscreenCurrentlyActive || record.fullscreenActive);
    fullscreenReentryRequired = !!record.fullscreenReentryRequired;
    fullscreenStatus = record.fullscreenStatus || 'none';

    const shouldRender = options.renderOverlay !== false;

    if (securityState.isLocked) {
      if (shouldRender) {
        renderOverlay(securityState.lastViolationReason, securityState.lastViolationTimestamp || Date.now());
      }
      return { hydrated: true, isLocked: true };
    }

    // Preserved history without active lock
    hideActiveOverlay();

    return { hydrated: true, isLocked: false };
  }

  function showActiveOverlay() {
    if (securityState.isLocked) {
      renderOverlay(securityState.lastViolationReason, securityState.lastViolationTimestamp || Date.now());
    }
  }

  function hideActiveOverlay() {
    if (elements.overlay) {
      elements.overlay.classList.add('hidden');
    }
    if (typeof document !== 'undefined') {
      document.body.classList.remove('exam-security-locked');
    }
  }

  /**
   * Checks if examination is currently locked.
   */
  function isLocked() {
    return securityState.isLocked;
  }

  /**
   * Restores overlay state on page load if a lock record exists in localStorage.
   */
  function restoreOverlayIfLocked() {
    const cand = config.getCandidateContext() || {};
    const res = hydrateSecurityState(cand);
    return res.isLocked;
  }

  /**
   * Retrieves summary audit data for inclusion in Statement of Result.
   */
  function getSecuritySummary() {
    return {
      attemptId: securityState.attemptId,
      totalViolations: securityState.violationCount,
      totalFailedPinAttempts: securityState.failedPinAttempts,
      auditLog: JSON.parse(JSON.stringify(securityState.auditLog)),
      fullscreenStatus: fullscreenStatus,
      fullscreenWasEnteredForAttempt: fullscreenWasEnteredForAttempt,
      fullscreenCurrentlyActive: fullscreenCurrentlyActive,
      fullscreenReentryRequired: fullscreenReentryRequired
    };
  }

  /**
   * Truthfully records fullscreen operational state.
   */
  function recordFullscreenState(status, entered = false, active = false, reentryRequired = false) {
    fullscreenStatus = status;

    if (entered) {
      fullscreenWasEnteredForAttempt = true;
    }

    if (status === 'entered') {
      fullscreenWasEnteredForAttempt = true;
      fullscreenCurrentlyActive = true;
      fullscreenReentryRequired = false;
    } else if (status === 'exited') {
      fullscreenCurrentlyActive = false;
      fullscreenReentryRequired = true;
      // fullscreenWasEnteredForAttempt remains sticky true
    } else if (status === 'reentry_failed') {
      fullscreenCurrentlyActive = false;
      fullscreenReentryRequired = false;
      // fullscreenWasEnteredForAttempt remains sticky true
    } else if (status === 'denied' || status === 'unsupported') {
      fullscreenCurrentlyActive = false;
      fullscreenReentryRequired = false;
    } else if (status === 'none') {
      fullscreenWasEnteredForAttempt = false;
      fullscreenCurrentlyActive = false;
      fullscreenReentryRequired = false;
    } else {
      fullscreenCurrentlyActive = !!active;
      fullscreenReentryRequired = !!reentryRequired;
    }

    const currentRec = getStoredLockRecord();
    if (currentRec) {
      currentRec.fullscreenStatus = fullscreenStatus;
      currentRec.fullscreenEntered = fullscreenWasEnteredForAttempt;
      currentRec.fullscreenWasEnteredForAttempt = fullscreenWasEnteredForAttempt;
      currentRec.fullscreenActive = fullscreenCurrentlyActive;
      currentRec.fullscreenCurrentlyActive = fullscreenCurrentlyActive;
      currentRec.fullscreenReentryRequired = fullscreenReentryRequired;
      persistLockRecord(currentRec);
    }
  }

  function setFullscreenEnforced(enforced) {
    if (enforced) {
      recordFullscreenState('entered', true, true, false);
    } else {
      recordFullscreenState('exited', false, false, true);
    }
  }

  function isFullscreenEnforced() {
    return fullscreenCurrentlyActive;
  }

  function getFullscreenStatus() {
    return {
      status: fullscreenStatus,
      entered: fullscreenWasEnteredForAttempt,
      enforced: fullscreenCurrentlyActive,
      fullscreenWasEnteredForAttempt: fullscreenWasEnteredForAttempt,
      fullscreenCurrentlyActive: fullscreenCurrentlyActive,
      fullscreenReentryRequired: fullscreenReentryRequired,
      fullscreenStatus: fullscreenStatus
    };
  }

  /**
   * Initializes DOM elements and browser event listeners.
   */
  function init(options = {}) {
    config = Object.assign(config, options);

    if (typeof document === 'undefined') return;

    elements = {
      overlay: document.getElementById('security-overlay'),
      violationMeta: document.getElementById('security-violation-meta'),
      pinInput: document.getElementById('invigilator-pin-input'),
      errorMsg: document.getElementById('security-error-msg'),
      unlockBtn: document.getElementById('security-unlock-btn'),
      unlockForm: document.getElementById('security-unlock-form')
    };

    // Unlock form submission
    if (elements.unlockForm && typeof elements.unlockForm.addEventListener === 'function') {
      elements.unlockForm.addEventListener('submit', (e) => {
        e.preventDefault();
        if (elements.pinInput) {
          unlockCurrentIncident(elements.pinInput.value);
        }
      });
    }

    if (elements.unlockBtn && !elements.unlockForm && typeof elements.unlockBtn.addEventListener === 'function') {
      elements.unlockBtn.addEventListener('click', (e) => {
        e.preventDefault();
        if (elements.pinInput) {
          unlockCurrentIncident(elements.pinInput.value);
        }
      });
    }

    // Focus trap inside security overlay when active
    document.addEventListener('keydown', (e) => {
      if (!securityState.isLocked) return;

      // Prevent escape from dismissing dialog
      if (e.key === 'Escape') {
        e.preventDefault();
        e.stopPropagation();
        return;
      }

      // Trap Tab key inside overlay
      if (e.key === 'Tab' && elements.overlay && !elements.overlay.classList.contains('hidden')) {
        const focusable = elements.overlay.querySelectorAll('input, button, [tabindex]:not([tabindex="-1"])');
        if (focusable.length > 0) {
          const first = focusable[0];
          const last = focusable[focusable.length - 1];

          if (e.shiftKey && document.activeElement === first) {
            e.preventDefault();
            last.focus();
          } else if (!e.shiftKey && document.activeElement === last) {
            e.preventDefault();
            first.focus();
          }
        }
      }
    });

    // Event 1: Window Blur
    window.addEventListener('blur', () => {
      triggerLock('blur');
    });

    // Event 2: Document Visibility Change (Tab switch / browser minimize)
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        triggerLock('visibility_hidden');
      }
    });

    // Event 3: Page Hide
    window.addEventListener('pagehide', () => {
      triggerLock('page_hide');
    });

    // Event 4: Fullscreen Exit (if currently active)
    document.addEventListener('fullscreenchange', () => {
      if (fullscreenCurrentlyActive && !document.fullscreenElement) {
        triggerLock('fullscreen_exit');
      }
    });
  }

  // Export interface for Browser and Node.js
  const CBT_ANTI_CHEAT = {
    init,
    getCandidatePinsForDate,
    getValidPins,
    verifyPin,
    triggerLock,
    unlock: unlockCurrentIncident,
    unlockCurrentIncident,
    isLocked,
    restoreOverlayIfLocked,
    hydrateSecurityState,
    clearPersistentActiveLock,
    resetSecurityForNewAttempt,
    getSecuritySummary,
    clearLock: clearPersistentActiveLock,
    recordFullscreenState,
    setFullscreenEnforced,
    isFullscreenEnforced,
    getFullscreenStatus,
    showActiveOverlay,
    hideActiveOverlay,
    matchesAttempt,
    getLastReentryPromise: () => lastReentryPromise,
    _getSecurityState: () => securityState,
    _resetTransitionState: () => {
      isUnlockingTransition = false;
      lastTriggerTimestamp = 0;
    }
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = CBT_ANTI_CHEAT;
  }
  if (typeof window !== 'undefined') {
    window.CBT_ANTI_CHEAT = CBT_ANTI_CHEAT;
  }
})();
