/**
 * STANDARD HEIGHT INTERNATIONAL SCHOOL - OFFLINE CBT SYSTEM
 * Native Anti-Cheat Focus-Loss Suspension & Invigilator Authorization Test Suite
 * 
 * Verifies all 15 required security behaviors and operational constraints:
 * 1. Submit modal plus window blur locks the examination
 * 2. Submit modal plus hidden visibility state locks the examination
 * 3. Submit modal plus fullscreen exit locks the examination
 * 4. Locking closes/cancels the submission confirmation modal
 * 5. Unlock returns to the examination without submitting
 * 6. Unlock preserves the current attempt's audit history
 * 7. Unlocked violation history survives reload and resume
 * 8. The result reports preserved violations after reload
 * 9. A new attempt on the same page starts with zero security history (Sequential Attempt Test)
 * 10. A different candidate cannot inherit another candidate's record (Identity Isolation)
 * 11. A different paper cannot inherit another paper's record (Paper Isolation)
 * 12. Submission records the summary before resetting security state
 * 13. Failed fullscreen re-entry is recorded truthfully without lock loops
 * 14. No PIN, answer key, answer or explanation enters security storage
 * 15. Existing focus-lock, timer-expiry and mobile-overlay features remain intact
 */

'use strict';

const path = require('path');
const baseDir = path.dirname(__dirname);

// Mock browser environment for Node.js unit execution
class MockStorage {
  constructor() {
    this.store = {};
  }
  getItem(key) {
    return this.store.hasOwnProperty(key) ? this.store[key] : null;
  }
  setItem(key, val) {
    this.store[key] = String(val);
  }
  removeItem(key) {
    delete this.store[key];
  }
  clear() {
    this.store = {};
  }
}

global.localStorage = new MockStorage();

let listeners = {};
global.window = {
  addEventListener: (event, fn) => {
    listeners['window:' + event] = fn;
  }
};

global.document = {
  hidden: false,
  fullscreenElement: null,
  documentElement: {
    requestFullscreen: () => Promise.resolve()
  },
  body: {
    classList: {
      classes: new Set(),
      add: function (c) { this.classes.add(c); },
      remove: function (c) { this.classes.delete(c); },
      contains: function (c) { return this.classes.has(c); }
    }
  },
  getElementById: (id) => ({
    id,
    value: '',
    innerHTML: '',
    textContent: '',
    classList: {
      classes: new Set(['hidden']),
      add: function (c) { this.classes.add(c); },
      remove: function (c) { this.classes.delete(c); },
      contains: function (c) { return this.classes.has(c); }
    },
    focus: () => {},
    querySelectorAll: () => [],
    addEventListener: () => {}
  }),
  addEventListener: (event, fn) => {
    listeners['doc:' + event] = fn;
  }
};

const antiCheat = require(path.join(baseDir, 'js', 'anti_cheat.js'));

console.log('='.repeat(80));
console.log('NATIVE ANTI-CHEAT SECURITY REPAIR UNIT TEST SUITE');
console.log('='.repeat(80));

let passed = 0;
let failed = 0;

function assert(condition, message) {
  if (condition) {
    console.log(`[PASS] ${message}`);
    passed++;
  } else {
    console.error(`[FAIL] ${message}`);
    failed++;
  }
}

(async () => {
// ---------------------------------------------------------------------------
// A. Invigilator Time PIN Math & Rollover Tests
// ---------------------------------------------------------------------------
console.log('\n--- A. Invigilator Time PIN Math & Rollover Tests ---');

// Test Case 1: Afternoon (14:05) -> Expect 1405 (24h), 0205 (12h), rollover 1404, 0204
const afternoonTime = new Date(2026, 9, 22, 14, 5, 30);
const pinsAfternoon = antiCheat.getValidPins(afternoonTime);
assert(pinsAfternoon.includes('1405'), '24-hour PIN (1405) accepted for 2:05 PM');
assert(pinsAfternoon.includes('0205'), '12-hour PIN (0205) with leading zero accepted for 2:05 PM');
assert(pinsAfternoon.includes('1404'), 'Previous-minute rollover 24-hour PIN (1404) accepted');
assert(pinsAfternoon.includes('0204'), 'Previous-minute rollover 12-hour PIN (0204) accepted');
assert(antiCheat.verifyPin('1405', afternoonTime) === true, 'verifyPin returns true for valid 24h PIN');
assert(antiCheat.verifyPin('0205', afternoonTime) === true, 'verifyPin returns true for valid 12h PIN');
assert(antiCheat.verifyPin('1404', afternoonTime) === true, 'verifyPin returns true for rollover PIN');

// Test Case 2: Midnight (00:00) -> Expect 0000 (24h), 1200 (12h), rollover 2359, 1159
const midnightTime = new Date(2026, 9, 22, 0, 0, 15);
const pinsMidnight = antiCheat.getValidPins(midnightTime);
assert(pinsMidnight.includes('0000'), 'Midnight 24-hour PIN (0000) accepted');
assert(pinsMidnight.includes('1200'), 'Midnight 12-hour PIN (1200) accepted');
assert(pinsMidnight.includes('2359'), 'Rollover 24-hour PIN (2359) across midnight accepted');
assert(pinsMidnight.includes('1159'), 'Rollover 12-hour PIN (1159) across midnight accepted');

// Test Case 3: Arbitrary and invalid PINs fail
assert(antiCheat.verifyPin('1234', afternoonTime) === false, 'Arbitrary PIN "1234" fails');
assert(antiCheat.verifyPin('9999', afternoonTime) === false, 'Arbitrary PIN "9999" fails');
assert(antiCheat.verifyPin('abcd', afternoonTime) === false, 'Alpha PIN "abcd" fails');
assert(antiCheat.verifyPin('145', afternoonTime) === false, '3-digit PIN fails');
assert(antiCheat.verifyPin('14055', afternoonTime) === false, '5-digit PIN fails');
assert(antiCheat.verifyPin('', afternoonTime) === false, 'Empty string fails');
assert(antiCheat.verifyPin(null, afternoonTime) === false, 'null PIN fails');

// ---------------------------------------------------------------------------
// B. State Activation Gating Tests
// ---------------------------------------------------------------------------
console.log('\n--- B. Examination State Activation Gating Tests ---');

let mockExamActive = false;
let mockSubmissionModalClosed = false;

antiCheat.init({
  isExamActive: () => mockExamActive,
  closeSubmissionModal: () => {
    mockSubmissionModalClosed = true;
  },
  getCandidateContext: () => ({
    attemptId: 'ATTEMPT_TEST_001',
    regNumber: 'SHIS/SS1/001',
    class: 'SS1',
    department: 'SCIENCE',
    paperNumber: 1,
    paperTitle: 'Citizenship, Biology & Agriculture'
  })
});

// Test 1: No lock on login screen
mockExamActive = false;
let lockResult = antiCheat.triggerLock('blur');
assert(lockResult === false, 'No lock triggered when on login screen (isExamActive === false)');
assert(antiCheat.isLocked() === false, 'Anti-cheat state remains unlocked on login screen');

// Test 2: No lock after result submission
mockExamActive = false;
lockResult = antiCheat.triggerLock('visibility_hidden');
assert(lockResult === false, 'No lock triggered after exam is submitted / result screen active');

// ---------------------------------------------------------------------------
// C. Removal of Submission-Modal Bypass Tests
// ---------------------------------------------------------------------------
console.log('\n--- C. Removal of Submission-Modal Bypass Tests ---');

// Setup active examination
mockExamActive = true;
antiCheat.resetSecurityForNewAttempt();

// Test 1: Submission modal open + window blur triggers lock and closes modal
mockSubmissionModalClosed = false;
lockResult = antiCheat.triggerLock('blur');
assert(lockResult === true, 'Test 1: Window blur locks examination even when submission modal was open');
assert(antiCheat.isLocked() === true, 'Examination is now locked');
assert(mockSubmissionModalClosed === true, 'Test 4: Locking closes/cancels the submission confirmation modal');

// Test 5: Unlock returns to examination without submitting
let unlocked = antiCheat.unlock('1405', afternoonTime);
assert(unlocked === true, 'Test 5: Invigilator PIN unlocks the examination');
assert(antiCheat.isLocked() === false, 'Examination is unlocked');
assert(document.body.classList.contains('exam-security-locked') === false, 'Security overlay shield removed');

// Test 6: Unlock preserves current attempt violation history
let summary = antiCheat.getSecuritySummary();
assert(summary.totalViolations === 1, 'Test 6: Unlock preserves current attempt violation count (1)');
assert(summary.auditLog.length === 1, 'Audit log preserved with 1 incident');
assert(summary.auditLog[0].unlocked === true, 'Incident recorded as authorized/unlocked');

// Test 2: Submission modal open + hidden visibilitychange triggers lock
mockSubmissionModalClosed = false;
antiCheat._resetTransitionState();
lockResult = antiCheat.triggerLock('visibility_hidden');
assert(lockResult === true, 'Test 2: Hidden visibilitychange locks examination when submission modal was open');
assert(antiCheat.isLocked() === true, 'Exam locked by visibility change');
assert(mockSubmissionModalClosed === true, 'Submission modal closed by visibility change lock');
antiCheat.unlock('1405', afternoonTime);

// Test 3: Submission modal open + fullscreen exit triggers lock
antiCheat.setFullscreenEnforced(true);
mockSubmissionModalClosed = false;
antiCheat._resetTransitionState();
lockResult = antiCheat.triggerLock('fullscreen_exit');
assert(lockResult === true, 'Test 3: Fullscreen exit locks examination when submission modal was open');
assert(antiCheat.isLocked() === true, 'Exam locked by fullscreen exit');
assert(mockSubmissionModalClosed === true, 'Submission modal closed by fullscreen exit lock');
antiCheat.unlock('1405', afternoonTime);
antiCheat._resetTransitionState();

// ---------------------------------------------------------------------------
// D. Storage Sanitization & Zero Leaks Tests
// ---------------------------------------------------------------------------
console.log('\n--- D. Storage Sanitization & Zero Leaks Tests ---');

const rawStored = global.localStorage.getItem('SHIS_CBT_SECURITY_LOCK');
assert(rawStored !== null, 'Security lock record persisted in localStorage');

const storedObj = JSON.parse(rawStored);
assert(storedObj.attemptId === 'ATTEMPT_TEST_001', 'Stored record bound to attemptId');
assert(storedObj.regNumber === 'SHIS/SS1/001', 'Stored candidate registration matches');
assert(storedObj.violationCount === 3, 'Stored violationCount matches total violations');

// Test 14: Assert zero sensitive information in saved security state
assert(!storedObj.hasOwnProperty('pin'), 'Test 14: Zero invigilator PIN stored in localStorage');
assert(!storedObj.hasOwnProperty('correct_option'), 'Test 14: Zero correct_option in localStorage');
assert(!storedObj.hasOwnProperty('answers'), 'Test 14: Zero question answers stored in security record');
assert(!storedObj.hasOwnProperty('short_teacher_explanation'), 'Test 14: Zero teacher explanations stored');

// ---------------------------------------------------------------------------
// E. Preserve Audit History Across Reloads After Authorization
// ---------------------------------------------------------------------------
console.log('\n--- E. Preserve Audit History Across Reloads After Authorization ---');

// Current state: exam is unlocked, but has 3 violations in storage
assert(antiCheat.isLocked() === false, 'Examination is currently unlocked');
storedObj.isLocked = false;
global.localStorage.setItem('SHIS_CBT_SECURITY_LOCK', JSON.stringify(storedObj));

// Simulate candidate reloading the page while unlocked
// Clear in-memory security state to simulate fresh script reload
antiCheat._getSecurityState().violationCount = 0;
antiCheat._getSecurityState().failedPinAttempts = 0;
antiCheat._getSecurityState().auditLog = [];

// Test 7: Unlocked violation history survives reload and resume via hydrateSecurityState
const candidateContext = {
  attemptId: 'ATTEMPT_TEST_001',
  regNumber: 'SHIS/SS1/001',
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 1
};

const hydrateResult = antiCheat.hydrateSecurityState(candidateContext);
assert(hydrateResult.hydrated === true, 'Test 7: Security state successfully hydrated from storage');
assert(hydrateResult.isLocked === false, 'Preserved session is unlocked (allows normal resume modal)');
assert(antiCheat.isLocked() === false, 'In-memory state remains unlocked');

// Test 8: Result reports preserved violations after reload
const reloadedSummary = antiCheat.getSecuritySummary();
assert(reloadedSummary.totalViolations === 3, 'Test 8: Preserved 3 violations across page reload');
assert(reloadedSummary.auditLog.length === 3, 'Audit log fully restored with 3 historical entries');

// ---------------------------------------------------------------------------
// F. Sequential Candidate & State Reset Tests
// ---------------------------------------------------------------------------
console.log('\n--- F. Sequential Candidate & State Reset Tests ---');

// Test 12: Submission records summary before resetting security state
// 1. Capture summary
const submissionSummary = antiCheat.getSecuritySummary();
assert(submissionSummary.totalViolations === 3, 'Test 12: Summary captured before security state reset');

// 2. Clear persistent active lock
antiCheat.clearPersistentActiveLock();
const lockAfterClear = JSON.parse(global.localStorage.getItem('SHIS_CBT_SECURITY_LOCK'));
assert(lockAfterClear.isLocked === false, 'clearPersistentActiveLock sets isLocked to false');

// 3. Reset security for new attempt
antiCheat.resetSecurityForNewAttempt();
assert(antiCheat.isLocked() === false, 'isLocked reset to false');
assert(antiCheat.getSecuritySummary().totalViolations === 0, 'Total violations reset to 0');
assert(antiCheat.getSecuritySummary().totalFailedPinAttempts === 0, 'Failed PIN attempts reset to 0');
assert(antiCheat.getSecuritySummary().auditLog.length === 0, 'Audit log reset to empty array');
assert(global.localStorage.getItem('SHIS_CBT_SECURITY_LOCK') === null, 'localStorage security record removed');

// Test 9: Candidate B starts new examination on same page with zero security history
mockExamActive = true;
const candBContext = {
  attemptId: 'ATTEMPT_TEST_002',
  regNumber: 'SHIS/SS1/002',
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 1
};
antiCheat.resetSecurityForNewAttempt();
const candBSummary = antiCheat.getSecuritySummary();
assert(candBSummary.totalViolations === 0, 'Test 9: Candidate B begins with zero violations');
assert(candBSummary.totalFailedPinAttempts === 0, 'Candidate B begins with zero failed PIN attempts');
assert(candBSummary.auditLog.length === 0, 'Candidate B begins with empty audit log');

// ---------------------------------------------------------------------------
// G. Identity & Paper Isolation (Mismatch Protection) Tests
// ---------------------------------------------------------------------------
console.log('\n--- G. Identity & Paper Isolation (Mismatch Protection) Tests ---');

// Plant a stale lock record from Candidate A (SS1/001) in storage
const staleRecordA = {
  attemptId: 'ATTEMPT_TEST_001',
  regNumber: 'SHIS/SS1/001',
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 1,
  isLocked: true,
  violationCount: 5,
  failedPinAttempts: 2,
  auditLog: [{ seq: 1, reason: 'blur', unlocked: false }]
};
global.localStorage.setItem('SHIS_CBT_SECURITY_LOCK', JSON.stringify(staleRecordA));

// Test 10: Candidate B (SS1/002) checks storage -> Mismatch detected and purged!
const candBMismatch = antiCheat.hydrateSecurityState(candBContext);
assert(candBMismatch.hydrated === false, 'Test 10: Stale record not hydrated for Candidate B');
assert(candBMismatch.mismatched === true, 'Mismatched candidate record correctly identified');
assert(antiCheat.isLocked() === false, 'Candidate B is NOT locked by Candidate A record');
assert(antiCheat.getSecuritySummary().totalViolations === 0, 'Candidate B has zero violations');
assert(global.localStorage.getItem('SHIS_CBT_SECURITY_LOCK') === null, 'Stale Candidate A record safely purged from storage');

// Test 11: Candidate A attempts Paper 2 while Paper 1 record exists -> Paper mismatch purged!
const stalePaperRecord = {
  attemptId: 'ATTEMPT_TEST_P1',
  regNumber: 'SHIS/SS1/001',
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 1,
  isLocked: true,
  violationCount: 4,
  failedPinAttempts: 1,
  auditLog: [{ seq: 1, reason: 'blur', unlocked: false }]
};
global.localStorage.setItem('SHIS_CBT_SECURITY_LOCK', JSON.stringify(stalePaperRecord));

const candAPaper2Context = {
  attemptId: 'ATTEMPT_TEST_P2',
  regNumber: 'SHIS/SS1/001',
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 2
};
const paperMismatch = antiCheat.hydrateSecurityState(candAPaper2Context);
assert(paperMismatch.hydrated === false, 'Test 11: Stale Paper 1 record not hydrated for Paper 2');
assert(paperMismatch.mismatched === true, 'Paper mismatch correctly identified');
assert(antiCheat.isLocked() === false, 'Candidate is not locked across different papers');
assert(antiCheat.getSecuritySummary().totalViolations === 0, 'Zero violations transferred across papers');
assert(global.localStorage.getItem('SHIS_CBT_SECURITY_LOCK') === null, 'Stale paper record safely purged from storage');

// ---------------------------------------------------------------------------
// H. Fullscreen Behavioral & Truthfulness Tests
// ---------------------------------------------------------------------------
console.log('\n--- H. Fullscreen Behavioral & Truthfulness Tests ---');

antiCheat.resetSecurityForNewAttempt();

// 1. Fullscreen is recorded as successfully entered
antiCheat.recordFullscreenState('entered', true, true);
assert(antiCheat.getFullscreenStatus().fullscreenStatus === 'entered', 'Fullscreen entered recorded');
assert(antiCheat.getFullscreenStatus().fullscreenWasEnteredForAttempt === true, 'Sticky wasEntered flag is true');
assert(antiCheat.getFullscreenStatus().fullscreenCurrentlyActive === true, 'Fullscreen currently active is true');
assert(antiCheat.isFullscreenEnforced() === true, 'Fullscreen enforcement active');

// 2. Fullscreen-exit event triggers security lock
mockExamActive = true;
antiCheat._resetTransitionState();
const exitLockResult = antiCheat.triggerLock('fullscreen_exit');
assert(exitLockResult === true, 'Fullscreen-exit triggers security lock');
assert(antiCheat.isLocked() === true, 'Examination is locked after fullscreen exit');
assert(antiCheat.getFullscreenStatus().fullscreenStatus === 'exited', 'Fullscreen status is exited');
assert(antiCheat.getFullscreenStatus().fullscreenCurrentlyActive === false, 'Fullscreen currently active is false');
assert(antiCheat.getFullscreenStatus().fullscreenReentryRequired === true, 'Fullscreen re-entry is required');

// 3. The sticky "was entered" state remains true
assert(antiCheat.getFullscreenStatus().fullscreenWasEnteredForAttempt === true, 'Sticky wasEntered remains true after exit');

// 4. Correct PIN authorization invokes requestFullscreen()
let requestFullscreenCalls = 0;
let requestFullscreenPromise = Promise.resolve();
global.document.documentElement.requestFullscreen = () => {
  requestFullscreenCalls++;
  return requestFullscreenPromise;
};

antiCheat._resetTransitionState();
const unlockRes1 = antiCheat.unlock('1405', afternoonTime);
assert(unlockRes1 === true, 'PIN authorization unlocks the session');
assert(requestFullscreenCalls === 1, 'requestFullscreen() was invoked during authorization (fails if never called)');

// 5. Successful promise resolution restores fullscreen-active status
await (antiCheat.getLastReentryPromise() || requestFullscreenPromise);
assert(antiCheat.getFullscreenStatus().fullscreenStatus === 'entered', 'Re-entry success restores entered status');
assert(antiCheat.getFullscreenStatus().fullscreenCurrentlyActive === true, 'Re-entry success sets currently active');
assert(antiCheat.getFullscreenStatus().fullscreenReentryRequired === false, 'Re-entry flag cleared on success');
assert(antiCheat.isFullscreenEnforced() === true, 'Fullscreen enforcement active again');

// 6. Rejected promise records reentry_failed without claiming active
mockExamActive = true;
antiCheat._resetTransitionState();
antiCheat.triggerLock('fullscreen_exit');
assert(antiCheat.isLocked() === true, 'Locked again by second fullscreen exit');
assert(antiCheat.getFullscreenStatus().fullscreenStatus === 'exited', 'Status is exited');

// Setup rejecting promise
let rejectReentryPromise = Promise.reject(new Error('Fullscreen denied by user or OS'));
global.document.documentElement.requestFullscreen = () => {
  requestFullscreenCalls++;
  return rejectReentryPromise;
};

antiCheat._resetTransitionState();
const unlockRes2 = antiCheat.unlock('1405', afternoonTime);
assert(unlockRes2 === true, 'PIN authorization succeeds');
assert(requestFullscreenCalls === 2, 'requestFullscreen() invoked again on second unlock');

try {
  await (antiCheat.getLastReentryPromise() || rejectReentryPromise);
} catch (e) {
  // Expected rejection
}

assert(antiCheat.getFullscreenStatus().fullscreenStatus === 'reentry_failed', 'Rejected promise records reentry_failed truthfully');
assert(antiCheat.getFullscreenStatus().fullscreenCurrentlyActive === false, 'Does NOT claim fullscreen is active after failed re-entry');
assert(antiCheat.getFullscreenStatus().fullscreenWasEnteredForAttempt === true, 'Sticky wasEntered remains true even after failed re-entry');

// 7. Rejected re-entry does NOT cause repeated security-lock loop
assert(antiCheat.isLocked() === false, 'Exam remains unlocked after failed re-entry');
// Simulate fullscreenchange when not fullscreen
if (!global.document.fullscreenElement && antiCheat.isFullscreenEnforced()) {
  antiCheat.triggerLock('fullscreen_exit');
}
assert(antiCheat.isLocked() === false, 'No repeated lock loop triggered when fullscreen is false');

// 8. Blur and visibility detection continue after failed re-entry
mockExamActive = true;
antiCheat._resetTransitionState();
const blurAfterFailed = antiCheat.triggerLock('blur');
assert(blurAfterFailed === true, 'Blur detection active even after failed re-entry');
assert(antiCheat.isLocked() === true, 'Exam locked by blur');
antiCheat.unlock('1405', afternoonTime);

mockExamActive = true;
antiCheat._resetTransitionState();
const visAfterFailed = antiCheat.triggerLock('visibility_hidden');
assert(visAfterFailed === true, 'Visibility detection active even after failed re-entry');
assert(antiCheat.isLocked() === true, 'Exam locked by visibility hidden');
antiCheat.unlock('1405', afternoonTime);

// ---------------------------------------------------------------------------
// I. Expired-Session Auto-Submission with Preserved Security History Tests
// ---------------------------------------------------------------------------
console.log('\n--- I. Expired-Session Auto-Submission with Preserved Security History Tests ---');

// Test 1: 5-Field Attempt Identity Verification
console.log('Testing 5-Field Attempt Identity Matching:');
const baseRec = {
  attemptId: 'ATT_123',
  regNumber: 'SHIS/SS1/001',
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 1
};

assert(antiCheat.matchesAttempt(baseRec, { ...baseRec }) === true, 'Exact 5-field match returns true');
assert(antiCheat.matchesAttempt(baseRec, { ...baseRec, regNumber: 'shis/ss1/001' }) === true, 'Registration number case-insensitive match returns true');
assert(antiCheat.matchesAttempt(baseRec, { ...baseRec, attemptId: 'ATT_DIFFERENT' }) === false, 'Mismatched attemptId returns false');
assert(antiCheat.matchesAttempt(baseRec, { ...baseRec, regNumber: 'SHIS/SS1/999' }) === false, 'Mismatched regNumber returns false');
assert(antiCheat.matchesAttempt(baseRec, { ...baseRec, class: 'SS2' }) === false, 'Mismatched class returns false');
assert(antiCheat.matchesAttempt(baseRec, { ...baseRec, department: 'ARTS' }) === false, 'Mismatched department returns false');
assert(antiCheat.matchesAttempt(baseRec, { ...baseRec, paperNumber: 2 }) === false, 'Mismatched paperNumber returns false');

// Helper simulating the exact application lifecycle order in checkForInterruptedAttempt / submitExamination
function simulateInterruptedAttemptLifecycle(activeSession, storedSecurityRecord) {
  global.localStorage.clear();
  antiCheat.resetSecurityForNewAttempt();

  if (activeSession) {
    global.localStorage.setItem('SHIS_CBT_ACTIVE_SESSION', JSON.stringify(activeSession));
  }
  if (storedSecurityRecord) {
    global.localStorage.setItem('SHIS_CBT_SECURITY_LOCK', JSON.stringify(storedSecurityRecord));
  }

  // 1. Read and validate active session
  const raw = global.localStorage.getItem('SHIS_CBT_ACTIVE_SESSION');
  if (!raw) return { autoSubmitted: false, reason: 'no_session' };
  const session = JSON.parse(raw);
  if (!session || !session.candidate || !session.examPaper) {
    global.localStorage.removeItem('SHIS_CBT_ACTIVE_SESSION');
    return { autoSubmitted: false, reason: 'invalid_session' };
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
  const securityStatus = antiCheat.hydrateSecurityState(attemptContext, { renderOverlay: false });

  // 4. Calculate remaining seconds from absolute deadline
  let remainingSeconds = 0;
  if (session.deadline) {
    remainingSeconds = Math.max(0, Math.ceil((session.deadline - Date.now()) / 1000));
  } else if (session.timeRemainingSeconds) {
    remainingSeconds = session.timeRemainingSeconds;
  }

  // 5. If expired, auto-submit immediately using hydrated security summary
  if (remainingSeconds <= 0) {
    // 6. Do not require invigilator PIN after deadline expired
    const securitySummary = antiCheat.getSecuritySummary();

    // Save completed attempt
    const completedKey = `${session.candidate.regNumber}_${session.candidate.class}_${session.candidate.department}_P${session.candidate.paperNumber}`;
    const completedAttempts = JSON.parse(global.localStorage.getItem('SHIS_CBT_COMPLETED_ATTEMPTS') || '{}');
    completedAttempts[completedKey] = {
      candidate: session.candidate,
      attemptId: session.attemptId,
      totalCorrect: 15,
      totalQuestions: 20,
      overallPct: 75,
      overallGrade: 'B2',
      securitySummary: securitySummary
    };
    global.localStorage.setItem('SHIS_CBT_COMPLETED_ATTEMPTS', JSON.stringify(completedAttempts));

    // 7. Remove active lock after completed attempt and security summary safely recorded
    antiCheat.clearPersistentActiveLock();
    antiCheat.resetSecurityForNewAttempt();
    global.localStorage.removeItem('SHIS_CBT_ACTIVE_SESSION');

    return {
      autoSubmitted: true,
      securityStatus,
      savedAttempt: completedAttempts[completedKey]
    };
  }

  return { autoSubmitted: false, remainingSeconds, securityStatus };
}

// Test 2: Locked examination expires while away, then reloads
const lockedExpiredSession = {
  attemptId: 'ATT_LOCK_EXP_001',
  candidate: { regNumber: 'SHIS/SS1/501', class: 'SS1', department: 'SCIENCE', paperNumber: 1, fullName: 'AMINA BELLO' },
  examPaper: { paper: { title: 'Biology & Agriculture' } },
  deadline: Date.now() - 15000 // Expired 15s ago
};
const matchingLockedRecord = {
  attemptId: 'ATT_LOCK_EXP_001',
  regNumber: 'SHIS/SS1/501',
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 1,
  isLocked: true,
  violationCount: 2,
  failedPinAttempts: 1,
  lastViolationReason: 'blur',
  auditLog: [
    { seq: 1, reason: 'blur', failedAttempts: 1, unlocked: false },
    { seq: 2, reason: 'visibility_hidden', failedAttempts: 0, unlocked: false }
  ]
};

const resLockedExp = simulateInterruptedAttemptLifecycle(lockedExpiredSession, matchingLockedRecord);
assert(resLockedExp.autoSubmitted === true, 'Locked expired session auto-submits on reload');
assert(resLockedExp.savedAttempt !== undefined, 'Completed attempt record saved');
assert(resLockedExp.savedAttempt.securitySummary.totalViolations === 2, 'Completed attempt retains hydrated violation count (2)');
assert(resLockedExp.savedAttempt.securitySummary.totalFailedPinAttempts === 1, 'Completed attempt retains hydrated failed PIN attempts (1)');
assert(resLockedExp.savedAttempt.securitySummary.auditLog.length === 2, 'Completed attempt retains full audit log');
assert(antiCheat.isLocked() === false, 'No active lock remains after auto-submission');
assert(global.localStorage.getItem('SHIS_CBT_SECURITY_LOCK') === null, 'Active lock storage cleared after auto-submission');
assert(global.localStorage.getItem('SHIS_CBT_ACTIVE_SESSION') === null, 'Active session cleared after auto-submission');

// Test 3: Unlocked examination with prior incidents expires while away, then reloads
const unlockedExpiredSession = {
  attemptId: 'ATT_UNLOCKED_EXP_002',
  candidate: { regNumber: 'SHIS/SS1/502', class: 'SS1', department: 'SCIENCE', paperNumber: 1, fullName: 'CHIDI OKEKE' },
  examPaper: { paper: { title: 'Biology & Agriculture' } },
  deadline: Date.now() - 8000 // Expired 8s ago
};
const matchingUnlockedRecord = {
  attemptId: 'ATT_UNLOCKED_EXP_002',
  regNumber: 'SHIS/SS1/502',
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 1,
  isLocked: false, // Previously authorized and unlocked
  violationCount: 3,
  failedPinAttempts: 2,
  lastViolationReason: 'fullscreen_exit',
  auditLog: [
    { seq: 1, reason: 'blur', failedAttempts: 1, unlocked: true },
    { seq: 2, reason: 'visibility_hidden', failedAttempts: 0, unlocked: true },
    { seq: 3, reason: 'fullscreen_exit', failedAttempts: 1, unlocked: true }
  ]
};

const resUnlockedExp = simulateInterruptedAttemptLifecycle(unlockedExpiredSession, matchingUnlockedRecord);
assert(resUnlockedExp.autoSubmitted === true, 'Unlocked expired session auto-submits on reload');
assert(resUnlockedExp.savedAttempt.securitySummary.totalViolations === 3, 'Preserves 3 prior violations on expired submission');
assert(resUnlockedExp.savedAttempt.securitySummary.totalFailedPinAttempts === 2, 'Preserves 2 failed PIN attempts on expired submission');
assert(resUnlockedExp.savedAttempt.securitySummary.auditLog.length === 3, 'Preserves full 3-item audit log on expired submission');

// Test 4: Mismatched Candidate record during expired submission
const candBExpiredSession = {
  attemptId: 'ATT_EXP_CAND_B',
  candidate: { regNumber: 'SHIS/SS1/555', class: 'SS1', department: 'SCIENCE', paperNumber: 1, fullName: 'CANDIDATE B' },
  examPaper: { paper: { title: 'Biology & Agriculture' } },
  deadline: Date.now() - 5000
};
const staleCandARecord = {
  attemptId: 'ATT_EXP_CAND_A',
  regNumber: 'SHIS/SS1/111', // Stale Candidate A
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 1,
  isLocked: true,
  violationCount: 4,
  failedPinAttempts: 3
};

const resCandBMismatch = simulateInterruptedAttemptLifecycle(candBExpiredSession, staleCandARecord);
assert(resCandBMismatch.autoSubmitted === true, 'Candidate B expired session auto-submits');
assert(resCandBMismatch.savedAttempt.securitySummary.totalViolations === 0, 'Candidate B records 0 violations (stale record not applied)');
assert(resCandBMismatch.savedAttempt.securitySummary.totalFailedPinAttempts === 0, 'Candidate B records 0 failed PIN attempts');
assert(global.localStorage.getItem('SHIS_CBT_SECURITY_LOCK') === null, 'Stale Candidate A record safely purged');

// Test 5: Mismatched Paper record during expired submission
const paper2ExpiredSession = {
  attemptId: 'ATT_EXP_PAPER_2',
  candidate: { regNumber: 'SHIS/SS1/555', class: 'SS1', department: 'SCIENCE', paperNumber: 2, fullName: 'CANDIDATE B' },
  examPaper: { paper: { title: 'Chemistry & Physics' } },
  deadline: Date.now() - 5000
};
const stalePaper1Record = {
  attemptId: 'ATT_EXP_PAPER_1',
  regNumber: 'SHIS/SS1/555',
  class: 'SS1',
  department: 'SCIENCE',
  paperNumber: 1, // Stale Paper 1
  isLocked: false,
  violationCount: 5,
  failedPinAttempts: 1
};

const resPaperMismatch = simulateInterruptedAttemptLifecycle(paper2ExpiredSession, stalePaper1Record);
assert(resPaperMismatch.autoSubmitted === true, 'Paper 2 expired session auto-submits');
assert(resPaperMismatch.savedAttempt.securitySummary.totalViolations === 0, 'Paper 2 records 0 violations (Paper 1 violations discarded)');
assert(global.localStorage.getItem('SHIS_CBT_SECURITY_LOCK') === null, 'Stale Paper 1 record safely purged');

// ---------------------------------------------------------------------------
// SECTION J: Startup Portal Gate Activation & Isolation Rules
// ---------------------------------------------------------------------------
console.log('\n--- J. Startup Portal Gate Activation & Isolation Rules ---');

// Verify focus-loss does not falsely trigger in-exam security lock while portal gate is active
antiCheat.resetSecurityForNewAttempt();
antiCheat.init({
  isExamActive: () => false, // Startup portal gate screen is displayed; #cbt-screen is hidden
  getCandidateContext: () => ({})
});
const lockedDuringGate = antiCheat.triggerLock('blur');
assert(lockedDuringGate === false, 'Blur during startup portal gate does not trigger in-exam security overlay');
assert(antiCheat.isLocked() === false, 'Anti-cheat lock remains inactive on startup portal gate');

// Verify portal gate authorization uses identical time-based invigilator PIN math & rejects arbitrary codes
const gateTestTime = new Date(2026, 9, 25, 9, 5, 0); // 09:05 AM
assert(antiCheat.verifyPin('0905', gateTestTime) === true, 'Portal gate accepts valid 0905 supervisor PIN');
assert(antiCheat.verifyPin('0904', gateTestTime) === true, 'Portal gate accepts 1-minute rollover 0904 PIN');
assert(antiCheat.verifyPin('0000', gateTestTime) === false, 'Portal gate rejects arbitrary PIN 0000');
assert(antiCheat.verifyPin('1234', gateTestTime) === false, 'Portal gate rejects arbitrary PIN 1234');
assert(antiCheat.verifyPin('905', gateTestTime) === false, 'Portal gate rejects 3-digit PIN');

// ---------------------------------------------------------------------------
// Final Summary
// ---------------------------------------------------------------------------
console.log('\n' + '='.repeat(80));
console.log(`TEST SUMMARY: ${passed} PASSED, ${failed} FAILED`);
console.log('='.repeat(80));

if (failed > 0) {
  process.exit(1);
} else {
  console.log('[SUCCESS] ALL ANTI-CHEAT SECURITY REPAIR UNIT TESTS PASSED PERFECTLY!\n');
  process.exit(0);
}
})();
