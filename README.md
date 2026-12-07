# Standard Height International School — First Term CBT System

An offline-capable, zero-dependency Computer-Based Testing (CBT) examination system developed for **Standard Height International School** to conduct academic First Term examinations across **Senior Secondary 1 (SS1)**, **Senior Secondary 2 (SS2)**, and **Senior Secondary 3 (SS3)**.

---

## 1. Deployment & Access Modes

The CBT platform is designed for flexible delivery in both web-hosted and offline computer laboratory environments:

### Option A: Online Web Deployment (GitHub Pages)
- Deployed directly as a static web application hosted on GitHub Pages or any static web host.
- Candidates navigate to the published URL and access the full examination interface directly in modern web browsers (Microsoft Edge, Google Chrome, Mozilla Firefox, or Safari).
- An **Offline Download** option is integrated at the bottom of the start page, allowing students or proctors to download the complete standalone application with a single click.

### Option B: Standalone Single-File Application (`offline_cbt.html`)
- Standalone self-contained single-file edition:
  ```
  offline_cbt.html
  ```
- **100% Offline:** Requires **no internet connection**, **no web server**, and **no installation**.
- All styles, question banks (1,763 verified questions across 18 subjects), curriculum alignment tables, deterministic selection logic, anti-cheat suspension, absolute deadline timers, and local storage scoring logic are inlined into this standalone file.
- Double-click `offline_cbt.html` on any workstation running Microsoft Edge, Chrome, Firefox, or Safari to begin.

### Option C: Modular Source Repository
- Open `index.html` locally in a modern browser.
- Modular architecture cleanly separating `css/style.css`, data JSON files (`data/`), JavaScript application engines (`js/`), and test automation (`scripts/`).

---

## 2. Departmental Examination Papers & Durations

Examinations are organized by academic department (Science, Commercial, Arts) into 15 paper entries (including universal shared Paper 4 and Paper 5). All question counts and exam durations are **dynamically computed**:

- **Three-Subject Papers:** Contain **60 questions** (20 questions per subject) and last **45 minutes**.
- **Two-Subject Papers:** Contain **40 questions** (20 questions per subject) and last **30 minutes**.
- **Single-Subject Paper (Paper 5):** Contains **20 questions** drawn weighted from the 25-item Diction bank and lasts **15 minutes**.

### Science Department
- **Paper 1 (45 mins • 60 Qs):** Citizenship and Heritage Studies + Biology + Agricultural Science
- **Paper 2 (45 mins • 60 Qs):** English Language + Physics + Chemistry
- **Paper 3 (45 mins • 60 Qs):** Economics + Further Mathematics + Geography
- **Paper 4 (30 mins • 40 Qs):** General Mathematics + Digital Technologies *(Universal Shared Paper)*
- **Paper 5 (15 mins • 20 Qs):** Diction (Oral English) *(Universal Shared Paper)*

### Commercial Department
- **Paper 1 (30 mins • 40 Qs):** Citizenship and Heritage Studies + Financial Accounting
- **Paper 2 (30 mins • 40 Qs):** English Language + Commerce
- **Paper 3 (45 mins • 60 Qs):** Economics + Government + Marketing
- **Paper 4 (30 mins • 40 Qs):** General Mathematics + Digital Technologies *(Universal Shared Paper)*
- **Paper 5 (15 mins • 20 Qs):** Diction (Oral English) *(Universal Shared Paper)*

### Arts Department
- **Paper 1 (30 mins • 40 Qs):** Citizenship and Heritage Studies + Christian Religious Studies
- **Paper 2 (30 mins • 40 Qs):** English Language + Government
- **Paper 3 (30 mins • 40 Qs):** Economics + Literature in English
- **Paper 4 (30 mins • 40 Qs):** General Mathematics + Digital Technologies *(Universal Shared Paper)*
- **Paper 5 (15 mins • 20 Qs):** Diction (Oral English) *(Universal Shared Paper)*

---

## 3. Examination Features & Candidate Interface

### Start Screen & Supervisor Access Gate
- **Startup Portal Gate:** Requires dynamic invigilator authorization PIN (`HHMM` 24h/12h clock with 1-minute rollover) on initial page load, page refresh, and post-exam return before revealing candidate registration or the offline bundle download link. Gate unlock state stays strictly in memory (`isPortalUnlocked`) so reloads re-lock automatically.
- Enter Candidate Full Name (SURNAME First Middle) and Registration Number (e.g., `SHIS/SS1/014`).
- Select Class Level (`SS1`, `SS2`, or `SS3`), Academic Department, and Paper Combination.
- The start screen dynamically displays the subject list, question quota, duration, and pass mark before the candidate begins.
- Includes a prominent **Download Offline CBT** section at the bottom (revealed after invigilator unlock) for offline use.

### Examination Console & Question Palette
- **Sticky Status Bar:** Displays candidate particulars, total answered count, progress percentage, and a live countdown timer.
- **Timer Alerts:** Switches to warm amber when under 5 minutes remaining, and high-visibility red when under 1 minute remaining.
- **Auto-Submit Only on Timer Expiry:** Auto-submission triggers **only when the timer reaches 00:00**. The examination **never auto-submits** merely when a candidate switches tabs, minimizes the window, or loses focus.
- **Subject Tabs:** Candidates can navigate freely between subjects. Answers and flags are preserved across subjects.
- **Question Palette Console:** Interactive numbered matrix color-coded for:
  - Blue: Current Question
  - Green: Answered Question
  - Amber (with star): Flagged for Review
  - White: Unanswered Question

### Keyboard Shortcuts
- `A`, `B`, `C`, `D`: Select corresponding option.
- `←` (Left Arrow) or `P`: Go to Previous Question.
- `→` (Right Arrow) or `N`: Go to Next Question.
- `F`: Toggle "Flag for Review".
- `Space` / `Enter`: Activate selected option.

### Final Submission Warning
- When the candidate clicks **Submit Paper** (or advances past the final question), a confirmation dialog appears showing:
  - Exact count of answered vs. unanswered questions.
  - Section-by-section breakdown of completed questions.
  - A clear warning if unanswered questions remain.

---

## 4. State Persistence, Auto-Recovery & Retake Lock

### Offline Session Persistence & Absolute Deadline Security (`localStorage`)
The application continuously saves candidate state to the browser's local storage:
- Selected question set
- Candidate answers
- Flagged questions
- Current subject section and question index
- **Absolute Deadline (`deadline`):** Stored as an epoch timestamp (`Date.now() + durationSeconds * 1000`). This prevents clock manipulation or pausing. If the candidate closes the tab, minimizes the browser, or experiences power loss, the examination clock continues running against real time.

If a candidate re-opens `offline_cbt.html` or `index.html` after disruption:
1. **If time remains:** The **Resume Interrupted Examination** dialog appears with candidate details, answered question count, and live countdown. Clicking **Resume Examination** restores the exact state.
2. **If deadline has passed:** The application detects expiration upon reload and **immediately auto-submits** the paper using the last saved answers, taking the candidate directly to the official Statement of Result. Historical focus violations and failed PIN attempts are truthfully preserved.

### Retake Lock & Cross-Department Shared Paper Enforcement
To ensure examination integrity, the system records completed and submitted papers under `SHIS_CBT_COMPLETED_ATTEMPTS`:
- Once submitted, the combination of `Registration Number + Class + Department + Paper` is **locked**.
- **Cross-Department Lock for Shared Paper 4 (General Mathematics & Digital Technologies):** Managed via `sharedGroupKey: 'SHARED_MATH_DIGITAL'`. A candidate who completes Paper 4 under Science is automatically prevented from attempting Paper 4 under Commercial or Arts with the same registration number.
- Any attempt to retake a completed paper is blocked with an alert:
  *"Examination Retake Locked: Candidate has already completed and submitted this paper. Policy permits only one submission per paper on this device."*

> **Notice to Examination Administrators:**  
> This retake lock is enforced locally in workstation `localStorage`. To clear completed attempts for authorized administrative re-sits or new examination cohorts, open the browser developer console (`F12`) and run:
> ```javascript
> localStorage.clear();
> location.reload();
> ```

---

## 5. Security & Native Anti-Cheat Focus-Loss Suspension

- **Active Focus-Loss Detection:** While an examination is in progress, the system detects `window.blur`, `document.visibilitychange` (tab hidden or window minimized), `pagehide`, and `fullscreenchange` (when fullscreen was initiated).
- **Opaque Security Overlay:** When focus is lost, an opaque `#08111e` shield instantly conceals all examination questions, options, candidate answers, and navigation controls.
- **Invigilator Authorization PIN:** Continuation requires human proctor authorization using dynamic time math (`HHMM` in 24h or 12h format based on workstation local time, with 1-minute rollover grace).
- **Continuous Timer:** The absolute epoch timer continues running while locked; losing focus provides zero additional time.
- **Submission-Modal Protection:** External focus events trigger a lock even if the candidate has the Submit confirmation modal open; the submission modal is cancelled and the candidate is returned to the active examination upon unlock.
- **Active DOM Sanitization:** Question objects in active memory have `correct_option` and explanation stripped during active paper rendering. Correct answers and teacher explanations are strictly withheld from the candidate result screen.
- **Print Formatting:** Custom `@media print` styling formats the Statement of Result as an official institutional transcript suitable for physical printing or PDF export.

> [!IMPORTANT]
> ### Client-Side Operational Safeguards & Anti-Cheat Limitations
> A client-side web application running in a standard browser cannot physically restrict operating-system level window managers, task switchers, or keyboard shortcuts (like `Alt+Tab` or `Windows Key`). The native anti-cheat system detects standard browser focus, visibility, and fullscreen changes and suspends the examination when those events occur.
>
> For formal, high-stakes institutional examinations, Standard Height International School should deploy this application in conjunction with standard physical and workstation safeguards:
> 1. Active invigilation and proctoring in the computer examination hall.
> 2. Running Microsoft Edge or Google Chrome in dedicated Kiosk Mode (`--kiosk --disable-devtools`).
> 3. Disabling operating-system task-switching shortcuts via Windows Group Policy or safe exam kiosk shells.

---

## 6. Question Bank & Curriculum Verification Summary

- **SS1 Master Question Bank:** 584 questions across 18 subjects (559 NERDC subjects + 25 Diction items).
- **SS2 Master Question Bank:** 589 questions across 18 subjects (564 NERDC subjects + 25 Diction items).
- **SS3 Master Question Bank:** 590 questions across 18 subjects (565 NERDC subjects + 25 Diction items).
- **Total Master Repository:** **1,763 questions** (`18` subjects × `3` classes = `54` pools).
- **Curriculum Classification:** 655 total week records evaluated (435 teachable weeks, 220 non-instructional excluded weeks).
- **Fail-Closed Selection Gatekeeper:** Strict `matchCurriculumRecord` ensures questions without verified teachable curriculum records are rejected.
- **Option Length Balancing:** Combined overall 26.8% (472 / 1,763) uniquely longest correct options, eliminating test-taking option-length bias.

---

## 7. Rebuilding the Standalone Offline File

Administrators can recompile the single-file bundle at any time after making changes to modular source files:

```bash
# Recompiles index.html, style.css, curriculum, paper config, banks, selector, and anti-cheat into offline_cbt.html
python scripts/build_offline_bundle.py
```

The resulting `offline_cbt.html` file (1.91 MB) is completely self-contained and ready for offline distribution.

---

## 8. Automated Test Suite & Validation Commands

All test runners operate offline via Node.js or Python:

```bash
# Anti-Cheat Security & Portal Gate Unit Test Suite (132 assertions)
node scripts/test_anti_cheat.js

# Fail-Closed Curriculum Matcher & Selector Gatekeeper (18 tests)
node scripts/test_curriculum_matcher.js

# JavaScript Curriculum Architecture & Seed Sanity (21 assertions)
node scripts/validate_curriculum.js

# Python Curriculum Schema & Scheme Verifier (51 schemes)
python scripts/validate_curriculum.py

# Question Bank Quality, Format & Balance Validators
python scripts/validate_ss1_questions.py
python scripts/validate_ss2_questions.py
python scripts/validate_ss3_questions.py

# Curriculum Alignment Verifier (1,763 questions across 18 subjects)
python scripts/curriculum_aligner.py

# Cross-Class Duplicate and Template Audit
python scripts/audit_duplicates_and_distractors.py

# Week-Count-Normalized Probability Sampling Simulation (1,000 seeds per subject)
node scripts/verify_normalized_probability.js

# Standalone Bundle & Artifact Consistency Audit
python scripts/verify_artifact_consistency.py

# Real Microsoft Edge Browser Automation Suite (CDP) - 13 Tests (incl. Portal Gate, Paper 5 Diction & Random Shuffling)
# Tests responsive layout across 1440px, 768px, 390px, 360px (zero overflow),
# interactive exam flow, absolute deadline auto-submit, anti-cheat overlay, and retake locks.
python scripts/real_browser_test.py
```

