"""
REAL BROWSER AUTOMATED TEST SUITE (Microsoft Edge via Chrome DevTools Protocol)
Standard Height International School - Offline CBT System (cbt_questions_v2)

Tests:
1. Multi-viewport responsive layout (1440x1000, 768x1024, 390x844, 360x800) with zero horizontal overflow.
2. Candidate registration, class, department, and paper configuration.
3. Exam session initialization, timer start, absolute deadline storage in localStorage.
4. Answering questions, option selection, navigation, flagging, tab switching, and state persistence.
5. Modal confirmation, paper submission, Statement of Result rendering, score/grade calculation, and zero answer leaks.
6. Single-paper retake lock enforcement.
7. Cross-department retake lock for Shared Paper 4 (Science <-> Commercial <-> Arts via SHARED_MATH_DIGITAL).
8. Absolute deadline expiration and auto-submit on page reload.
9. Absence of candidate-facing 'Discard Attempt' button.
10. Native anti-cheat focus-loss suspension, invigilator PIN math, persistent recovery, and Statement of Result audit.
"""
import asyncio
import base64
import json
import os
import subprocess
import time
import urllib.request
import websockets

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not os.path.exists(EDGE_PATH):
    EDGE_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_URL = f"file:///{BASE_DIR.replace(chr(92), '/')}/offline_cbt.html"
PORT = 9222
USER_DATA_DIR = os.path.join(BASE_DIR, ".browser_test_profile")

class CDPClient:
    def __init__(self, ws_url):
        self.ws_url = ws_url
        self.ws = None
        self.msg_id = 0

    async def connect(self):
        self.ws = await websockets.connect(self.ws_url, max_size=50 * 1024 * 1024)

    async def send_cmd(self, method, params=None):
        self.msg_id += 1
        call_id = self.msg_id
        msg = {"id": call_id, "method": method, "params": params or {}}
        await self.ws.send(json.dumps(msg))
        while True:
            resp_raw = await self.ws.recv()
            resp = json.loads(resp_raw)
            if resp.get("id") == call_id:
                if "error" in resp:
                    raise Exception(f"CDP Error in {method}: {resp['error']}")
                return resp.get("result", {})

    async def evaluate(self, expr):
        res = await self.send_cmd("Runtime.evaluate", {
            "expression": expr,
            "returnByValue": True,
            "awaitPromise": True
        })
        if "exceptionDetails" in res:
            raise Exception(f"JS Exception in evaluate: {res['exceptionDetails']}")
        val = res.get("result", {}).get("value")
        return val

    async def set_viewport(self, width, height, mobile=False):
        await self.send_cmd("Emulation.setDeviceMetricsOverride", {
            "width": width,
            "height": height,
            "deviceScaleFactor": 1,
            "mobile": mobile,
            "dontSetVisibleSize": False
        })
        await asyncio.sleep(0.3)

    async def capture_screenshot(self, output_path):
        if not os.path.isabs(output_path):
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            output_path = os.path.join(base_dir, output_path)
        res = await self.send_cmd("Page.captureScreenshot", {"format": "png"})
        data = base64.b64decode(res["data"])
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(data)
        return output_path

    async def close(self):
        if self.ws:
            await self.ws.close()

async def run_tests():
    print("==================================================================")
    print("STARTING REAL BROWSER (EDGE) CBT AUTOMATED TEST SUITE")
    print(f"Browser Binary: {EDGE_PATH}")
    print(f"Application Target: {APP_URL}")
    print("==================================================================\n")

    proc = subprocess.Popen([
        EDGE_PATH,
        "--headless=new",
        f"--remote-debugging-port={PORT}",
        "--no-first-run",
        "--no-default-browser-check",
        f"--user-data-dir={USER_DATA_DIR}"
    ])

    tabs = None
    for attempt in range(15):
        try:
            resp = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json")
            tabs = json.loads(resp.read().decode())
            if tabs and len(tabs) > 0 and "webSocketDebuggerUrl" in tabs[0]:
                break
        except Exception:
            time.sleep(0.5)

    if not tabs or "webSocketDebuggerUrl" not in tabs[0]:
        raise RuntimeError("Failed to connect to Microsoft Edge CDP debugging endpoint.")

    ws_url = tabs[0]["webSocketDebuggerUrl"]

    try:
        client = CDPClient(ws_url)
        await client.connect()
        await client.send_cmd("Page.enable")
        await client.send_cmd("Runtime.enable")

        print(f"[*] Navigating to {APP_URL}...")
        await client.send_cmd("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(2)

        # Clear localStorage & fresh reload
        await client.evaluate("localStorage.clear();")
        await client.send_cmd("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(2)

        async def unlock_portal_gate():
            for _ in range(50):
                ready = await client.evaluate("Boolean(window.CBT_ANTI_CHEAT && document.getElementById('portal-gate-unlock-btn'))")
                if ready:
                    break
                await asyncio.sleep(0.1)
            return await client.evaluate("""
                (() => {
                    const pins = window.CBT_ANTI_CHEAT.getValidPins();
                    const input = document.getElementById('portal-gate-pin-input');
                    const btn = document.getElementById('portal-gate-unlock-btn');
                    if (!input || !btn) return { ok: false, error: 'Portal gate elements missing' };
                    input.value = pins[0];
                    btn.click();
                    const gateHidden = document.getElementById('portal-gate-screen').classList.contains('hidden');
                    const loginVisible = !document.getElementById('login-screen').classList.contains('hidden');
                    return { ok: gateHidden && loginVisible, gateHidden, loginVisible };
                })()
            """)

        test_results = []

        # ----------------------------------------------------------------------
        # TEST 1: Multi-Viewport Responsive Layout, Element Bounding Boxes & Zero Overflow
        # ----------------------------------------------------------------------
        print("[TEST 1] Testing Multi-Viewport Responsive Layout, Element Bounding Boxes & Zero Overflow...")

        layout_failures = []

        PORTAL_GATE_BOX_ITEMS_JS = """[
            { name: '.app-header', sel: '.app-header' },
            { name: '.portal-gate-wrapper', sel: '.portal-gate-wrapper' },
            { name: '.portal-gate-header', sel: '.portal-gate-header' },
            { name: '#portal-gate-pin-input', sel: '#portal-gate-pin-input' },
            { name: '#portal-gate-unlock-btn', sel: '#portal-gate-unlock-btn' }
        ]"""

        # Audit Portal Gate responsive boxes before unlocking (at 1440, 768, 390, 360)
        for gname, gw, gh, gmob in [("Desktop", 1440, 1000, False), ("Tablet", 768, 1024, False), ("Mobile Large", 390, 844, True), ("Mobile Small", 360, 800, True)]:
            await client.set_viewport(gw, gh, mobile=gmob)
            await asyncio.sleep(0.25)
            # Re-verify audit helper uses portal-gate card
            gres = await client.evaluate(f"""
                (() => {{
                    const iw = window.innerWidth;
                    const sw = document.documentElement.scrollWidth;
                    const errs = [];
                    for (const item of {PORTAL_GATE_BOX_ITEMS_JS}) {{
                        const el = document.querySelector(item.sel);
                        if (!el) {{ errs.push(item.name + ' missing'); continue; }}
                        const r = el.getBoundingClientRect();
                        if (r.left < -0.5) errs.push(item.name + ' left < 0');
                        if (r.right > iw + 0.5) errs.push(item.name + ' right > innerWidth');
                    }}
                    if (sw > iw) errs.push('scrollWidth > innerWidth');
                    return {{ sw, iw, errs }};
                }})()
            """)
            if gres['errs']:
                layout_failures.append(f"{gname} PortalGate: " + "; ".join(gres['errs']))

        await client.set_viewport(1440, 1000, mobile=False)
        await asyncio.sleep(0.2)
        unlock_res = await unlock_portal_gate()
        if not unlock_res.get("ok"):
            layout_failures.append(f"Portal gate initial unlock failed: {unlock_res}")

        # Helper to audit bounding boxes
        async def audit_screen_boxes(screen_name, elements_js, viewport_w, viewport_h):
            expr = f"""
                (() => {{
                    const iw = window.innerWidth;
                    const sw = document.documentElement.scrollWidth;
                    const errors = [];
                    const elementsToCheck = {elements_js};

                    const card = document.querySelector('#login-screen:not(.hidden)') || document.querySelector('#cbt-screen:not(.hidden) .question-card') || document.querySelector('#result-screen:not(.hidden) .result-container') || document.querySelector('#login-screen');
                    const cardRect = card ? card.getBoundingClientRect() : null;

                    for (const item of elementsToCheck) {{
                        const el = typeof item.getEl === 'function' ? item.getEl() : document.querySelector(item.sel);
                        if (!el) continue;
                        const rect = el.getBoundingClientRect();
                        if (rect.width === 0 && rect.height === 0) continue;

                        if (rect.left < -0.5) {{
                            errors.push(`${{item.name}} rect.left (${{rect.left.toFixed(1)}}px) < 0`);
                        }}
                        if (rect.right > iw + 0.5) {{
                            errors.push(`${{item.name}} rect.right (${{rect.right.toFixed(1)}}px) > innerWidth (${{iw}}px)`);
                        }}

                        if (cardRect && ['#student-name', '#reg-number', '#class-select', '#department-select', '#paper-select', '#start-btn'].includes(item.sel)) {{
                            if (rect.left < cardRect.left - 1.0 || rect.right > cardRect.right + 1.0) {{
                                errors.push(`${{item.name}} rect [${{rect.left.toFixed(1)}}, ${{rect.right.toFixed(1)}}] outside card [${{cardRect.left.toFixed(1)}}, ${{cardRect.right.toFixed(1)}}]`);
                            }}
                        }}
                    }}

                    if (sw > iw) {{
                        errors.push(`Document scrollWidth (${{sw}}px) > innerWidth (${{iw}}px)`);
                    }}

                    return {{
                        scrollWidth: sw,
                        innerWidth: iw,
                        errors: errors
                    }};
                }})()
            """
            return await client.evaluate(expr)

        LOGIN_BOX_ITEMS_JS = """[
            { name: '.app-header', sel: '.app-header' },
            { name: '.header-container', sel: '.header-container' },
            { name: '.school-titles', sel: '.school-titles' },
            { name: '.school-titles h1', sel: '.school-titles h1' },
            { name: '.school-titles h2', sel: '.school-titles h2' },
            { name: '.main-content', sel: '.main-content' },
            { name: '.login-wrapper', sel: '.login-wrapper' },
            { name: '#login-screen', sel: '#login-screen' },
            { name: '.login-heading', sel: '.login-heading' },
            { name: '.login-heading h2', sel: '.login-heading h2' },
            { name: '#student-name', sel: '#student-name' },
            { name: '#reg-number', sel: '#reg-number' },
            { name: '#class-select', sel: '#class-select' },
            { name: '#department-select', sel: '#department-select' },
            { name: '#paper-select', sel: '#paper-select' },
            { name: '.paper-info-box', sel: '.paper-info-box' },
            { name: '#paper-description', sel: '#paper-description' },
            { name: '#start-btn', sel: '#start-btn' },
            { name: '.offline-download-section', sel: '.offline-download-section' },
            { name: '#download-offline-btn', sel: '#download-offline-btn' }
        ]"""

        EXAM_BOX_ITEMS_JS = """[
            { name: '.app-header', sel: '.app-header' },
            { name: '.header-container', sel: '.header-container' },
            { name: '.school-titles', sel: '.school-titles' },
            { name: '.cbt-container', sel: '.cbt-container' },
            { name: '.exam-info-bar', sel: '.exam-info-bar' },
            { name: '.candidate-meta', sel: '.candidate-meta' },
            { name: '#disp-student-name', sel: '#disp-student-name' },
            { name: '#disp-reg-num', sel: '#disp-reg-num' },
            { name: '#timer-box-container', sel: '#timer-box-container' },
            { name: '#timer-display', sel: '#timer-display' },
            { name: '#subject-tabs-container', sel: '#subject-tabs-container' },
            { name: '.subject-tab-btn', sel: '.subject-tab-btn' },
            { name: '.question-card', sel: '.question-card' },
            { name: '#question-number-badge', sel: '#question-number-badge' },
            { name: '#curriculum-topic-badge', sel: '#curriculum-topic-badge' },
            { name: '#question-body', sel: '#question-body' },
            { name: '#options-list', sel: '#options-list' },
            { name: '.option-item', sel: '.option-item' },
            { name: '.nav-actions', sel: '.nav-actions' },
            { name: '#prev-btn', sel: '#prev-btn' },
            { name: '#next-btn', sel: '#next-btn' },
            { name: '#flag-btn', sel: '#flag-btn' },
            { name: '.matrix-card', sel: '.matrix-card' },
            { name: '#matrix-container', sel: '#matrix-container' },
            { name: '.matrix-btn', sel: '.matrix-btn' }
        ]"""

        RESULT_BOX_ITEMS_JS = """[
            { name: '.app-header', sel: '.app-header' },
            { name: '.header-container', sel: '.header-container' },
            { name: '.school-titles', sel: '.school-titles' },
            { name: '.result-container', sel: '.result-container' },
            { name: '.result-header', sel: '.result-header' },
            { name: '.result-meta-grid', sel: '.result-meta-grid' },
            { name: '.result-table-wrapper', sel: '.result-table-wrapper' },
            { name: '#overall-score-box', sel: '#overall-score-box' },
            { name: '.result-footer-actions', sel: '.result-footer-actions' },
            { name: '#new-exam-btn', sel: '#new-exam-btn' },
            { name: '#print-result-btn', sel: '#print-result-btn' }
        ]"""

        # Functional validation of the offline download section
        download_check = await client.evaluate("""
            (() => {
                const sec = document.querySelector('.offline-download-section');
                if (!sec) return { ok: false, error: 'Offline download section missing' };
                const h3 = sec.querySelector('#offline-download-heading');
                if (!h3 || !h3.textContent.includes('Need to use the CBT without internet?')) {
                    return { ok: false, error: 'Download heading mismatch or missing' };
                }
                const btn = sec.querySelector('#download-offline-btn');
                if (!btn) return { ok: false, error: 'Download button missing' };
                const href = btn.getAttribute('href');
                const downloadAttr = btn.getAttribute('download');
                const text = btn.textContent.trim();
                if (href !== './offline_cbt.html' && !href.endsWith('offline_cbt.html')) {
                    return { ok: false, error: `Download button href is '${href}', expected './offline_cbt.html'` };
                }
                if (downloadAttr !== 'offline_cbt.html') {
                    return { ok: false, error: `Download attribute is '${downloadAttr}', expected 'offline_cbt.html'` };
                }
                if (!text.includes('Download Offline CBT')) {
                    return { ok: false, error: `Download button text is '${text}', expected 'Download Offline CBT'` };
                }
                const note = sec.querySelector('.offline-download-note');
                if (!note || !note.textContent.includes('No installation or internet connection is required after download.')) {
                    return { ok: false, error: 'Download note text mismatch or missing' };
                }
                // Verify clicking download button does not start exam or create session keys
                btn.focus();
                const sessionBefore = localStorage.getItem('SHIS_CBT_ACTIVE_SESSION');
                if (sessionBefore) {
                    return { ok: false, error: 'Session created prematurely by download control' };
                }
                return { ok: true };
            })()
        """)
        if not download_check.get("ok"):
            layout_failures.append(f"Offline Download Section: {download_check.get('error')}")
        else:
            print(f"    [PASS] Offline download section validated: heading, href, download attribute, note text verified")

        # 1. Desktop & Tablet Login Verification
        for name, w, h in [("Desktop", 1440, 1000), ("Tablet", 768, 1024)]:
            await client.set_viewport(w, h, mobile=False)
            await asyncio.sleep(0.3)
            res = await audit_screen_boxes(f"{name} Login", LOGIN_BOX_ITEMS_JS, w, h)
            print(f"    - {name} ({w}x{h}) Login: scrollWidth={res['scrollWidth']}px, innerWidth={res['innerWidth']}px | Errors={len(res['errors'])}")
            if res['errors']:
                layout_failures.append(f"{name} Login: " + "; ".join(res['errors']))

        # 2. Comprehensive Mobile Viewport Lifecycle Testing (390px and 360px across Login, Exam, Result)
        mobile_targets = [
            ("Mobile Large (390x844)", 390, 844, "390"),
            ("Mobile Small (360x800)", 360, 800, "360")
        ]

        for desc, w, h, prefix in mobile_targets:
            print(f"\n  --- Full Lifecycle Mobile Verification: {desc} ---")
            await client.evaluate("localStorage.clear();")
            await client.send_cmd("Page.navigate", {"url": APP_URL})
            await asyncio.sleep(1.5)
            await unlock_portal_gate()
            await client.set_viewport(w, h, mobile=True)
            await asyncio.sleep(0.4)

            # View A: Login Screen
            login_audit = await audit_screen_boxes(f"{desc} Login", LOGIN_BOX_ITEMS_JS, w, h)
            login_shot = f"screenshots/screenshot_{prefix}_login.png"
            await client.capture_screenshot(login_shot)
            # Also write screenshot_<prefix>.png for backwards compatibility
            await client.capture_screenshot(f"screenshots/screenshot_{prefix}.png")
            print(f"    - [Login View] Saved: {login_shot} | Errors={len(login_audit['errors'])}")
            if login_audit['errors']:
                layout_failures.append(f"{desc} Login: " + "; ".join(login_audit['errors']))

            # View B: Start Examination -> Exam Screen
            await client.evaluate(f"""
                (() => {{
                    document.getElementById('student-name').value = 'MOBILE CANDIDATE {prefix}';
                    document.getElementById('reg-number').value = 'SHIS/MOB/{prefix}';
                    document.getElementById('class-select').value = 'SS1';
                    document.getElementById('class-select').dispatchEvent(new Event('change'));
                    document.getElementById('department-select').value = 'SCIENCE';
                    document.getElementById('department-select').dispatchEvent(new Event('change'));
                    document.getElementById('paper-select').value = '1';
                    document.getElementById('paper-select').dispatchEvent(new Event('change'));
                }})()
            """)
            await asyncio.sleep(0.3)
            await client.evaluate("document.getElementById('start-btn').click();")
            await asyncio.sleep(0.6)

            exam_audit = await audit_screen_boxes(f"{desc} Exam", EXAM_BOX_ITEMS_JS, w, h)
            exam_shot = f"screenshots/screenshot_{prefix}_exam.png"
            await client.capture_screenshot(exam_shot)
            print(f"    - [Exam View] Saved: {exam_shot} | Errors={len(exam_audit['errors'])}")
            if exam_audit['errors']:
                layout_failures.append(f"{desc} Exam: " + "; ".join(exam_audit['errors']))

            # Confirm download button is hidden during active exam
            dl_hidden = await client.evaluate("""
                (() => {
                    const btn = document.getElementById('download-offline-btn');
                    if (!btn) return true;
                    const loginScreen = document.getElementById('login-screen');
                    return loginScreen.classList.contains('hidden') || btn.offsetParent === null;
                })()
            """)
            if not dl_hidden:
                layout_failures.append(f"{desc} Exam: Download button remains visible during active examination")

            # View C: Submit Examination -> Result Screen
            await client.evaluate("""
                (() => {
                    const optA = document.querySelector('.option-item');
                    if (optA) optA.click();
                    document.getElementById('submit-exam-btn').click();
                })()
            """)
            await asyncio.sleep(0.4)
            await client.evaluate("document.getElementById('modal-confirm-btn').click();")
            await asyncio.sleep(0.6)

            result_audit = await audit_screen_boxes(f"{desc} Result", RESULT_BOX_ITEMS_JS, w, h)
            result_shot = f"screenshots/screenshot_{prefix}_result.png"
            await client.capture_screenshot(result_shot)
            print(f"    - [Result View] Saved: {result_shot} | Errors={len(result_audit['errors'])}")
            if result_audit['errors']:
                layout_failures.append(f"{desc} Result: " + "; ".join(result_audit['errors']))

        if not layout_failures:
            test_results.append(("Test 1: Responsive Layout & Zero Overflow", "PASS", "All viewports strictly within viewport bounds across Login, Exam, and Result screens; 6 mobile screenshots verified"))
            print("    -> PASS: Zero horizontal overflow and strict bounding box containment across all views and screen sizes.\n")
        else:
            test_results.append(("Test 1: Responsive Layout & Zero Overflow", "FAIL", "; ".join(layout_failures)))
            print("    -> FAIL:", layout_failures, "\n")

        # Reset environment & viewport for desktop tests 2 through 9
        await client.evaluate("localStorage.clear();")
        await client.send_cmd("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(1.5)
        await unlock_portal_gate()
        await client.set_viewport(1440, 1000, mobile=False)

        # ----------------------------------------------------------------------
        # TEST 2: Registration, Paper Summary & Configuration
        # ----------------------------------------------------------------------
        print("[TEST 2] Testing Registration, Department & Paper Selection...")
        await client.evaluate("""
            (() => {
                document.getElementById('student-name').value = 'CHUKWUMA OBIOMA';
                document.getElementById('reg-number').value = 'SHIS/SS2/014';
                document.getElementById('class-select').value = 'SS2';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'SCIENCE';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '1';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
            })()
        """)
        await asyncio.sleep(0.3)

        summary_text = await client.evaluate("document.getElementById('paper-description').textContent") or ""
        start_btn_disabled = await client.evaluate("document.getElementById('start-btn').disabled")
        print(f"    - Dynamic Paper Summary: {summary_text.strip()[:100]}...")
        print(f"    - Start button disabled: {start_btn_disabled}")

        if "60 Questions" in summary_text and "45 Minutes" in summary_text and not start_btn_disabled:
            test_results.append(("Test 2: Registration & Paper Config", "PASS", "Dynamic 60 Qs, 45 mins calculated correctly"))
            print("    -> PASS: Paper configuration calculated dynamically.\n")
        else:
            test_results.append(("Test 2: Registration & Paper Config", "FAIL", f"Summary: {summary_text}"))
            print("    -> FAIL: Paper configuration mismatch.\n")

        # ----------------------------------------------------------------------
        # TEST 3: Examination Interface & Absolute Deadline Start
        # ----------------------------------------------------------------------
        print("[TEST 3] Testing Exam Launch & Absolute Deadline Timer Initialization...")
        await client.evaluate("document.getElementById('start-btn').click();")
        await asyncio.sleep(0.5)

        exam_view_state = await client.evaluate("""
            (() => {
                return {
                    loginHidden: document.getElementById('login-screen').classList.contains('hidden'),
                    cbtVisible: !document.getElementById('cbt-screen').classList.contains('hidden'),
                    candName: document.getElementById('disp-student-name').textContent,
                    regNum: document.getElementById('disp-reg-num').textContent,
                    timerText: document.getElementById('timer-display').textContent,
                    tabCount: document.querySelectorAll('.subject-tab-btn').length,
                    matrixCount: document.querySelectorAll('.matrix-btn').length,
                    hasActiveSession: !!localStorage.getItem('SHIS_CBT_ACTIVE_SESSION')
                };
            })()
        """)
        print(f"    - Screen transition: Login hidden={exam_view_state['loginHidden']}, CBT visible={exam_view_state['cbtVisible']}")
        print(f"    - Candidate info displayed: '{exam_view_state['candName']}', Reg: '{exam_view_state['regNum']}'")
        print(f"    - Timer countdown displayed: '{exam_view_state['timerText']}'")
        print(f"    - Subject tabs count: {exam_view_state['tabCount']} (expected 3)")
        print(f"    - Question matrix buttons: {exam_view_state['matrixCount']} (expected 20)")

        # Verify absolute deadline saved in localStorage
        session_data = await client.evaluate("JSON.parse(localStorage.getItem('SHIS_CBT_ACTIVE_SESSION'))")
        has_deadline = session_data and "deadline" in session_data and session_data["deadline"] > time.time() * 1000
        print(f"    - Absolute deadline stored in localStorage: {has_deadline} (deadline={session_data.get('deadline') if session_data else None})")

        if (exam_view_state['cbtVisible'] and exam_view_state['tabCount'] == 3 and 
            exam_view_state['matrixCount'] == 20 and has_deadline):
            test_results.append(("Test 3: Exam Launch & Timer Deadline", "PASS", "Exam UI rendered, 20 section questions in matrix, absolute deadline initialized"))
            print("    -> PASS: Exam started with verified absolute deadline.\n")
        else:
            test_results.append(("Test 3: Exam Launch & Timer Deadline", "FAIL", f"UI State: {exam_view_state}"))
            print("    -> FAIL: Exam UI launch error.\n")

        # ----------------------------------------------------------------------
        # TEST 4: Answering, Flagging, Navigation & State Persistence
        # ----------------------------------------------------------------------
        print("[TEST 4] Testing Answering, Flagging, Tab Switching & Navigation...")
        # Select Option B on Q1
        await client.evaluate("""
            (() => {
                const optB = document.querySelectorAll('.option-item')[1];
                if (optB) optB.click();
            })()
        """)
        await asyncio.sleep(0.2)

        # Flag Q1
        await client.evaluate("document.getElementById('flag-btn').click();")
        await asyncio.sleep(0.2)

        # Navigate Next
        await client.evaluate("document.getElementById('next-btn').click();")
        await asyncio.sleep(0.2)

        # Answer Option A on Q2
        await client.evaluate("""
            (() => {
                const optA = document.querySelectorAll('.option-item')[0];
                if (optA) optA.click();
            })()
        """)
        await asyncio.sleep(0.2)

        # Switch to Section 2 (Biology)
        await client.evaluate("document.querySelectorAll('.subject-tab-btn')[1].click();")
        await asyncio.sleep(0.2)

        # Answer Option C on Section 2 Q1 (Q21)
        await client.evaluate("""
            (() => {
                const optC = document.querySelectorAll('.option-item')[2];
                if (optC) optC.click();
            })()
        """)
        await asyncio.sleep(0.2)

        # Check state persistence
        interaction_state = await client.evaluate("""
            (() => {
                const session = JSON.parse(localStorage.getItem('SHIS_CBT_ACTIVE_SESSION') || '{}');
                return {
                    answersCount: Object.keys(session.answers || {}).length,
                    flaggedCount: Object.keys(session.flagged || {}).length,
                    badgeSec1: document.getElementById('tab-badge-0').textContent,
                    badgeSec2: document.getElementById('tab-badge-1').textContent
                };
            })()
        """)
        answers_saved = interaction_state['answersCount']
        flagged_saved = interaction_state['flaggedCount']
        print(f"    - Answers recorded in localStorage: {answers_saved} (expected 3)")
        print(f"    - Flagged questions in localStorage: {flagged_saved} (expected 1)")
        print(f"    - Section 1 Badge: {interaction_state['badgeSec1']} | Section 2 Badge: {interaction_state['badgeSec2']}")

        if answers_saved == 3 and flagged_saved == 1 and interaction_state['badgeSec1'] == "2/20":
            test_results.append(("Test 4: Answering, Flagging & Navigation", "PASS", "Answers, flags, and section badges updated accurately"))
            print("    -> PASS: Exam interactions functioning with zero data loss.\n")
        else:
            test_results.append(("Test 4: Answering, Flagging & Navigation", "FAIL", f"State: {interaction_state}"))
            print("    -> FAIL: State persistence mismatch.\n")

        # ----------------------------------------------------------------------
        # TEST 5: Paper Submission & Statement of Result Rendering
        # ----------------------------------------------------------------------
        print("[TEST 5] Testing Modal Confirmation & Statement of Result Rendering...")
        await client.evaluate("document.getElementById('submit-exam-btn').click();")
        await asyncio.sleep(0.3)

        modal_visible = await client.evaluate("!document.getElementById('modal-overlay').classList.contains('hidden')")
        print(f"    - Confirmation modal displayed: {modal_visible}")

        await client.evaluate("document.getElementById('modal-confirm-btn').click();")
        await asyncio.sleep(0.5)

        result_view_state = await client.evaluate("""
            (() => {
                return {
                    cbtHidden: document.getElementById('cbt-screen').classList.contains('hidden'),
                    resultVisible: !document.getElementById('result-screen').classList.contains('hidden'),
                    resCandName: document.getElementById('res-student-name').textContent,
                    resRegNum: document.getElementById('res-reg-num').textContent,
                    resTableRows: document.querySelectorAll('#result-table-body tr').length,
                    overallGradeText: document.getElementById('overall-score-box').textContent,
                    answersLeakedInDOM: document.querySelectorAll('.correct-answer-revealed, [data-correct]').length
                };
            })()
        """)
        print(f"    - Result Screen Visible: {result_view_state['resultVisible']}")
        print(f"    - Candidate: '{result_view_state['resCandName']}', Reg: '{result_view_state['resRegNum']}'")
        print(f"    - Result Table Subject Rows: {result_view_state['resTableRows']} (expected 3)")
        print(f"    - Overall Performance Box: '{result_view_state['overallGradeText'].strip()[:60]}...'")
        print(f"    - Answers leaked in DOM: {result_view_state['answersLeakedInDOM']}")

        active_cleared = await client.evaluate("localStorage.getItem('SHIS_CBT_ACTIVE_SESSION') === null")
        completed_saved = await client.evaluate("localStorage.getItem('SHIS_CBT_COMPLETED_ATTEMPTS') !== null")
        print(f"    - Active session cleared from localStorage: {active_cleared}")
        print(f"    - Completed attempt recorded in localStorage: {completed_saved}")

        if (result_view_state['resultVisible'] and result_view_state['resTableRows'] == 3 and 
            active_cleared and completed_saved and result_view_state['answersLeakedInDOM'] == 0):
            test_results.append(("Test 5: Submission & Result Sheet", "PASS", "Result sheet generated cleanly, zero answers leaked"))
            print("    -> PASS: Statement of result generated with zero answers leaked.\n")
        else:
            test_results.append(("Test 5: Submission & Result Sheet", "FAIL", f"Result view state: {result_view_state}"))
            print("    -> FAIL: Result view error.\n")

        # ----------------------------------------------------------------------
        # TEST 6: Single-Paper Retake Lock Enforcement
        # ----------------------------------------------------------------------
        print("[TEST 6] Testing Single-Paper Retake Lock Enforcement...")
        await client.evaluate("document.getElementById('new-exam-btn').click();")
        await asyncio.sleep(0.3)
        await unlock_portal_gate()
        await asyncio.sleep(0.2)

        await client.evaluate("""
            (() => {
                document.getElementById('reg-number').value = 'SHIS/SS2/014';
                document.getElementById('class-select').value = 'SS2';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'SCIENCE';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '1';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
                document.getElementById('reg-number').dispatchEvent(new Event('input'));
            })()
        """)
        await asyncio.sleep(0.3)

        lock_status = await client.evaluate("""
            (() => {
                return {
                    startBtnDisabled: document.getElementById('start-btn').disabled,
                    lockErrorVisible: !document.getElementById('lock-error').classList.contains('hidden'),
                    lockErrorMsg: document.getElementById('lock-error').textContent
                };
            })()
        """)
        print(f"    - Start button disabled: {lock_status['startBtnDisabled']}")
        print(f"    - Lock error displayed: {lock_status['lockErrorVisible']}")
        print(f"    - Lock error message: '{lock_status['lockErrorMsg'][:90]}...'")

        if lock_status['startBtnDisabled'] and lock_status['lockErrorVisible'] and "Retake Locked" in lock_status['lockErrorMsg']:
            test_results.append(("Test 6: Retake Lock Enforcement", "PASS", "Retake locked and Start button disabled"))
            print("    -> PASS: Candidate successfully locked out from retaking completed paper.\n")
        else:
            test_results.append(("Test 6: Retake Lock Enforcement", "FAIL", f"Lock status: {lock_status}"))
            print("    -> FAIL: Retake lock was not enforced.\n")

        # ----------------------------------------------------------------------
        # TEST 7: Cross-Department Retake Lock for Shared Paper 4
        # ----------------------------------------------------------------------
        print("[TEST 7] Testing Cross-Department Lock for Shared Paper 4 (SHARED_MATH_DIGITAL)...")
        await client.evaluate("""
            (() => {
                document.getElementById('student-name').value = 'FATIMA BELLO';
                document.getElementById('reg-number').value = 'SHIS/SS1/045';
                document.getElementById('class-select').value = 'SS1';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'SCIENCE';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '4';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
                document.getElementById('start-btn').click();
            })()
        """)
        await asyncio.sleep(0.4)

        # Submit paper 4
        await client.evaluate("""
            (() => {
                const opt = document.querySelectorAll('.option-item')[0];
                if (opt) opt.click();
                document.getElementById('submit-exam-btn').click();
                document.getElementById('modal-confirm-btn').click();
            })()
        """)
        await asyncio.sleep(0.4)

        # Return to start screen
        await client.evaluate("document.getElementById('new-exam-btn').click();")
        await asyncio.sleep(0.3)
        await unlock_portal_gate()
        await asyncio.sleep(0.2)

        # Select COMMERCIAL Department, Paper 4 for FATIMA BELLO
        await client.evaluate("""
            (() => {
                document.getElementById('reg-number').value = 'SHIS/SS1/045';
                document.getElementById('class-select').value = 'SS1';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'COMMERCIAL';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '4';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
                document.getElementById('reg-number').dispatchEvent(new Event('input'));
            })()
        """)
        await asyncio.sleep(0.3)

        commercial_lock = await client.evaluate("""
            (() => {
                return {
                    startBtnDisabled: document.getElementById('start-btn').disabled,
                    lockVisible: !document.getElementById('lock-error').classList.contains('hidden')
                };
            })()
        """)
        print(f"    - Attempting Commercial Paper 4: Start disabled={commercial_lock['startBtnDisabled']}, Lock msg visible={commercial_lock['lockVisible']}")

        # Select ARTS Department, Paper 4 for FATIMA BELLO
        await client.evaluate("""
            (() => {
                document.getElementById('department-select').value = 'ARTS';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '4';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
                document.getElementById('reg-number').dispatchEvent(new Event('input'));
            })()
        """)
        await asyncio.sleep(0.3)

        arts_lock = await client.evaluate("""
            (() => {
                return {
                    startBtnDisabled: document.getElementById('start-btn').disabled,
                    lockVisible: !document.getElementById('lock-error').classList.contains('hidden')
                };
            })()
        """)
        print(f"    - Attempting Arts Paper 4: Start disabled={arts_lock['startBtnDisabled']}, Lock msg visible={arts_lock['lockVisible']}")

        if commercial_lock['startBtnDisabled'] and arts_lock['startBtnDisabled']:
            test_results.append(("Test 7: Cross-Department Shared Paper Lock", "PASS", "Paper 4 locked across Commercial and Arts after Science completion"))
            print("    -> PASS: Shared Paper 4 completion lock enforced across all departments.\n")
        else:
            test_results.append(("Test 7: Cross-Department Shared Paper Lock", "FAIL", f"Com: {commercial_lock}, Arts: {arts_lock}"))
            print("    -> FAIL: Cross-department lock failed.\n")

        # ----------------------------------------------------------------------
        # TEST 8: Absolute Deadline Expiration & Immediate Auto-Submit on Reload
        # ----------------------------------------------------------------------
        print("[TEST 8] Testing Absolute Deadline Expiration & Immediate Auto-Submit on Reload...")
        # Step 8.1: Clear localStorage & reload to fresh start screen
        await client.evaluate("localStorage.clear();")
        await client.send_cmd("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(1.5)
        await unlock_portal_gate()
        await asyncio.sleep(0.2)

        # Step 8.2: Register candidate KABIRU MUSA, SS3, Science, Paper 2 (English, Physics, Chemistry)
        await client.evaluate("""
            (() => {
                document.getElementById('student-name').value = 'KABIRU MUSA';
                document.getElementById('reg-number').value = 'SHIS/SS3/099';
                document.getElementById('class-select').value = 'SS3';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'SCIENCE';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '2';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
            })()
        """)
        await asyncio.sleep(0.3)

        # Step 8.3: Start exam via genuine button click
        await client.evaluate("document.getElementById('start-btn').click();")
        await asyncio.sleep(0.5)

        # Verify active session has exactly 60 questions selected dynamically
        session_init = await client.evaluate("""
            (() => {
                const s = JSON.parse(localStorage.getItem('SHIS_CBT_ACTIVE_SESSION') || '{}');
                const totalQ = s.examPaper ? s.examPaper.totalQuestions : 0;
                const secCount = s.examPaper && s.examPaper.sections ? s.examPaper.sections.length : 0;
                return { totalQ, secCount };
            })()
        """)
        print(f"    - Genuine session generated: {session_init['totalQ']} questions across {session_init['secCount']} sections")

        # Step 8.4: Answer and flag questions across sections
        await client.evaluate("""
            (() => {
                // Section 1 (English) Q1: Choose Option A, Flag
                const optA = document.querySelectorAll('.option-item')[0];
                if (optA) optA.click();
                document.getElementById('flag-btn').click();

                // Section 1 Q2: Choose Option B
                document.getElementById('next-btn').click();
                const optB = document.querySelectorAll('.option-item')[1];
                if (optB) optB.click();

                // Switch to Section 2 (Physics) Q1: Choose Option C
                document.querySelectorAll('.subject-tab-btn')[1].click();
                const optC = document.querySelectorAll('.option-item')[2];
                if (optC) optC.click();

                // Switch to Section 3 (Chemistry) Q1: Choose Option D, Flag
                document.querySelectorAll('.subject-tab-btn')[2].click();
                const optD = document.querySelectorAll('.option-item')[3];
                if (optD) optD.click();
                document.getElementById('flag-btn').click();
            })()
        """)
        await asyncio.sleep(0.3)

        # Step 8.5: Recursive leak audit across entire session object
        leak_audit = await client.evaluate("""
            (() => {
                const raw = localStorage.getItem('SHIS_CBT_ACTIVE_SESSION');
                const session = JSON.parse(raw || '{}');
                const leakKeys = ['correct_option', 'short_teacher_explanation', 'teacher_explanation', 'explanation'];
                const leaks = [];

                function walk(val, path) {
                    if (val === null || val === undefined) return;
                    if (typeof val === 'object') {
                        if (Array.isArray(val)) {
                            val.forEach((item, idx) => walk(item, `${path}[${idx}]`));
                        } else {
                            for (const [k, v] of Object.entries(val)) {
                                const lower = k.toLowerCase();
                                if (leakKeys.includes(lower)) {
                                    leaks.push({ path: `${path}.${k}`, key: k, sample: String(v).slice(0, 40) });
                                }
                                walk(v, `${path}.${k}`);
                            }
                        }
                    }
                }

                walk(session, 'session');

                return {
                    leaksCount: leaks.length,
                    leaks: leaks,
                    answersCount: Object.keys(session.answers || {}).length,
                    flaggedCount: Object.keys(session.flagged || {}).length
                };
            })()
        """)
        print(f"    - Recursive security leak audit: {leak_audit['leaksCount']} answer/explanation leaks detected (expected 0)")
        print(f"    - Answers recorded: {leak_audit['answersCount']}, Flagged: {leak_audit['flaggedCount']}")
        if leak_audit['leaksCount'] > 0:
            print(f"    ! Leaks detected: {leak_audit['leaks']}")

        # Step 8.6: Calculate Expected Scores from authentic master bank before expiry
        expected_scores = await client.evaluate("""
            (() => {
                const session = JSON.parse(localStorage.getItem('SHIS_CBT_ACTIVE_SESSION') || '{}');
                const classBank = window.QUESTION_BANK_SS3;
                if (!session.examPaper || !classBank) return { error: 'Missing session or bank' };

                function calculateGrade(pct) {
                    if (pct >= 75) return { grade: 'A1', remark: 'Excellent' };
                    if (pct >= 70) return { grade: 'B2', remark: 'Very Good' };
                    if (pct >= 65) return { grade: 'B3', remark: 'Good' };
                    if (pct >= 60) return { grade: 'C4', remark: 'Credit' };
                    if (pct >= 55) return { grade: 'C5', remark: 'Credit' };
                    if (pct >= 50) return { grade: 'C6', remark: 'Credit' };
                    if (pct >= 45) return { grade: 'D7', remark: 'Pass' };
                    if (pct >= 40) return { grade: 'E8', remark: 'Pass' };
                    return { grade: 'F9', remark: 'Fail' };
                }

                let totalQuestions = 0;
                let totalCorrect = 0;
                const sections = [];

                session.examPaper.sections.forEach(sec => {
                    let secCorrect = 0;
                    const bankPool = classBank[sec.subject] || [];
                    sec.questions.forEach(q => {
                        const studentChoice = session.answers ? session.answers[q.id] : null;
                        const masterQ = bankPool.find(item => item.id === q.id);
                        const selectedText = (studentChoice && q.options && q.options[studentChoice]) ? String(q.options[studentChoice]).trim() : null;
                        const authenticText = (masterQ && masterQ.options && masterQ.correct_option) ? String(masterQ.options[masterQ.correct_option]).trim() : null;
                        if (selectedText && authenticText && selectedText === authenticText) {
                            secCorrect++;
                        }
                    });

                    const secTotal = sec.questions.length;
                    const secPct = secTotal > 0 ? Math.round((secCorrect / secTotal) * 100) : 0;
                    const gradeObj = calculateGrade(secPct);

                    totalQuestions += secTotal;
                    totalCorrect += secCorrect;

                    sections.push({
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

                return {
                    candidateName: session.candidate.fullName,
                    regNumber: session.candidate.regNumber,
                    totalQuestions,
                    totalCorrect,
                    overallPct,
                    overallGrade,
                    sections
                };
            })()
        """)
        print(f"    - Pre-expiry authentic score calculation:")
        print(f"      Candidate: {expected_scores['candidateName']} ({expected_scores['regNumber']})")
        print(f"      Overall Expected: {expected_scores['totalCorrect']}/{expected_scores['totalQuestions']} ({expected_scores['overallPct']}%) - Grade {expected_scores['overallGrade']['grade']}")
        for sec in expected_scores['sections']:
            print(f"      Section {sec['subject']}: {sec['correctCount']}/{sec['totalQuestions']} ({sec['percentage']}%) - Grade {sec['grade']}")

        # Step 8.7: Modify ONLY session.deadline to a past timestamp
        await client.evaluate("""
            (() => {
                const session = JSON.parse(localStorage.getItem('SHIS_CBT_ACTIVE_SESSION'));
                session.deadline = Date.now() - 60000;
                session.timeRemainingSeconds = 0;
                localStorage.setItem('SHIS_CBT_ACTIVE_SESSION', JSON.stringify(session));
            })()
        """)
        print("    - Updated session deadline to Date.now() - 60s in localStorage")

        # Step 8.8: Reload page via CDP Page.navigate
        await client.send_cmd("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(2)

        # Step 8.9: Read displayed Statement of Result & verify scoring against pre-calculated authentic bank values
        actual_results = await client.evaluate("""
            (() => {
                const resTableRows = [];
                document.querySelectorAll('#result-table-body tr').forEach(tr => {
                    const tds = tr.querySelectorAll('td');
                    if (tds.length >= 6) {
                        resTableRows.push({
                            subject: tds[0].textContent.trim(),
                            totalQuestions: parseInt(tds[1].textContent.trim(), 10),
                            scoreText: tds[2].textContent.trim(),
                            percentage: parseInt(tds[3].textContent.trim().replace('%', ''), 10),
                            grade: tds[4].textContent.trim(),
                            remark: tds[5].textContent.trim()
                        });
                    }
                });

                return {
                    loginHidden: document.getElementById('login-screen').classList.contains('hidden'),
                    cbtHidden: document.getElementById('cbt-screen').classList.contains('hidden'),
                    resultVisible: !document.getElementById('result-screen').classList.contains('hidden'),
                    resCandName: document.getElementById('res-student-name').textContent.trim(),
                    resRegNum: document.getElementById('res-reg-num').textContent.trim(),
                    overallScoreBoxText: document.getElementById('overall-score-box').textContent.trim(),
                    resTableRows: resTableRows,
                    activeCleared: localStorage.getItem('SHIS_CBT_ACTIVE_SESSION') === null,
                    completedRecorded: localStorage.getItem('SHIS_CBT_COMPLETED_ATTEMPTS') !== null
                };
            })()
        """)
        print(f"    - Reload after deadline passed: Result screen visible={actual_results['resultVisible']}")
        print(f"    - Displayed Candidate: '{actual_results['resCandName']}' ({actual_results['resRegNum']})")
        print(f"    - Displayed Rows: {len(actual_results['resTableRows'])} (expected {len(expected_scores['sections'])})")
        print(f"    - Displayed Overall Text: '{actual_results['overallScoreBoxText'][:75]}...'")

        # Verify score fidelity
        scoring_mismatches = []
        if len(actual_results['resTableRows']) != len(expected_scores['sections']):
            scoring_mismatches.append(f"Section row count mismatch: {len(actual_results['resTableRows'])} vs {len(expected_scores['sections'])}")
        else:
            for exp_sec, act_sec in zip(expected_scores['sections'], actual_results['resTableRows']):
                expected_score_text = f"{exp_sec['correctCount']} / {exp_sec['totalQuestions']}"
                if act_sec['subject'] != exp_sec['subject']:
                    scoring_mismatches.append(f"Subject mismatch: '{act_sec['subject']}' vs '{exp_sec['subject']}'")
                if act_sec['scoreText'] != expected_score_text:
                    scoring_mismatches.append(f"{exp_sec['subject']} score mismatch: '{act_sec['scoreText']}' vs '{expected_score_text}'")
                if act_sec['percentage'] != exp_sec['percentage']:
                    scoring_mismatches.append(f"{exp_sec['subject']} pct mismatch: {act_sec['percentage']} vs {exp_sec['percentage']}")
                if act_sec['grade'] != exp_sec['grade']:
                    scoring_mismatches.append(f"{exp_sec['subject']} grade mismatch: '{act_sec['grade']}' vs '{exp_sec['grade']}'")

        expected_overall_str = f"{expected_scores['totalCorrect']} / {expected_scores['totalQuestions']} ({expected_scores['overallPct']}%)"
        if expected_overall_str not in actual_results['overallScoreBoxText']:
            scoring_mismatches.append(f"Overall score mismatch: expected '{expected_overall_str}' in '{actual_results['overallScoreBoxText']}'")
        if f"Grade: {expected_scores['overallGrade']['grade']}" not in actual_results['overallScoreBoxText']:
            scoring_mismatches.append(f"Overall grade mismatch: expected '{expected_scores['overallGrade']['grade']}' in '{actual_results['overallScoreBoxText']}'")

        if scoring_mismatches:
            print(f"    ! Scoring mismatches detected: {scoring_mismatches}")
        else:
            print("    - Displayed section and overall scores MATCH authentic master bank calculation perfectly!")

        # Step 8.10: Verify retake lock is now active for KABIRU MUSA
        await client.evaluate("document.getElementById('new-exam-btn').click();")
        await asyncio.sleep(0.3)
        await unlock_portal_gate()
        await asyncio.sleep(0.2)
        await client.evaluate("""
            (() => {
                document.getElementById('reg-number').value = 'SHIS/SS3/099';
                document.getElementById('class-select').value = 'SS3';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'SCIENCE';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '2';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
                document.getElementById('reg-number').dispatchEvent(new Event('input'));
            })()
        """)
        await asyncio.sleep(0.3)
        retake_lock = await client.evaluate("""
            (() => {
                return {
                    startDisabled: document.getElementById('start-btn').disabled,
                    lockVisible: !document.getElementById('lock-error').classList.contains('hidden'),
                    lockErrorMsg: document.getElementById('lock-error').textContent
                };
            })()
        """)
        print(f"    - Attempting retake after auto-submit: Start button disabled={retake_lock['startDisabled']}, Lock message visible={retake_lock['lockVisible']}")

        test8_pass = (
            session_init['totalQ'] == 60 and
            leak_audit['leaksCount'] == 0 and
            len(scoring_mismatches) == 0 and
            actual_results['resultVisible'] and
            actual_results['activeCleared'] and
            actual_results['completedRecorded'] and
            "KABIRU MUSA" in actual_results['resCandName'] and
            len(actual_results['resTableRows']) == 3 and
            retake_lock['startDisabled'] and
            retake_lock['lockVisible']
        )

        if test8_pass:
            test_results.append(("Test 8: Absolute Deadline Auto-Submit & Grading Fidelity", "PASS", "Genuine 60-question exam auto-submitted on reload upon deadline expiry, zero recursive leaks, authentic master bank score fidelity verified, retake locked"))
            print("    -> PASS: Absolute deadline enforced, immediate auto-submit executed cleanly, scoring verified.\n")
        else:
            test_results.append(("Test 8: Absolute Deadline Auto-Submit & Grading Fidelity", "FAIL", f"Mismatches: {scoring_mismatches}, Leaks: {leak_audit['leaksCount']}, Retake lock: {retake_lock}"))
            print("    -> FAIL: Immediate auto-submit validation failed.\n")

        # ----------------------------------------------------------------------
        # TEST 9: Absence of Candidate-Facing Discard Attempt Button
        # ----------------------------------------------------------------------
        print("[TEST 9] Testing Absence of Candidate-Facing Discard Attempt Button...")
        discard_btn_in_dom = await client.evaluate("document.getElementById('resume-discard-btn') !== null")
        print(f"    - Candidate-facing Discard Attempt button exists in DOM: {discard_btn_in_dom}")

        if not discard_btn_in_dom:
            test_results.append(("Test 9: Absence of Discard Button", "PASS", "No candidate-facing Discard Attempt button exists"))
            print("    -> PASS: Discard attempt button successfully removed from candidate UI.\n")
        else:
            test_results.append(("Test 9: Absence of Discard Button", "FAIL", "Discard button still found in DOM"))
            print("    -> FAIL: Discard button still exists.\n")

        # ----------------------------------------------------------------------
        # TEST 10: Native Anti-Cheat Focus-Loss, PIN Authorization & Responsive Overlay
        # ----------------------------------------------------------------------
        print("[TEST 10] Testing Native Anti-Cheat Focus-Loss, PIN Authorization & Overlay Layout...")
        # 1. Reset storage and start an active examination
        await client.evaluate("localStorage.clear();")
        await client.send_cmd("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(1.5)
        await unlock_portal_gate()
        await client.set_viewport(1440, 1000, mobile=False)

        await client.evaluate("""
            (() => {
                document.getElementById('student-name').value = 'ANTI-CHEAT AUDIT CANDIDATE';
                document.getElementById('reg-number').value = 'SHIS/SS1/777';
                document.getElementById('class-select').value = 'SS1';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'SCIENCE';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '1';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
            })()
        """)
        await asyncio.sleep(0.3)
        await client.evaluate("document.getElementById('start-btn').click();")
        await asyncio.sleep(0.8)

        # Verify exam is active
        is_exam_screen_active = await client.evaluate("!document.getElementById('cbt-screen').classList.contains('hidden')")
        print(f"    - Examination active on screen: {is_exam_screen_active}")

        # 2. Trigger synthetic focus-loss event (window.blur)
        await client.evaluate("window.dispatchEvent(new Event('blur'));")
        await asyncio.sleep(0.4)

        # Verify overlay is active and exam is locked
        lock_status_1 = await client.evaluate("""
            (() => {
                const overlay = document.getElementById('security-overlay');
                const isOverlayVisible = overlay && !overlay.classList.contains('hidden');
                const hasBodyClass = document.body.classList.contains('exam-security-locked');
                const isLocked = window.CBT_ANTI_CHEAT ? window.CBT_ANTI_CHEAT.isLocked() : false;
                const storedRecord = localStorage.getItem('SHIS_CBT_SECURITY_LOCK');
                return {
                    isOverlayVisible,
                    hasBodyClass,
                    isLocked,
                    hasStoredRecord: storedRecord !== null
                };
            })()
        """)
        print(f"    - Triggered window.blur -> Overlay visible: {lock_status_1['isOverlayVisible']}, Body class: {lock_status_1['hasBodyClass']}, CBT_ANTI_CHEAT.isLocked: {lock_status_1['isLocked']}, Stored: {lock_status_1['hasStoredRecord']}")

        # 3. Test layout bounding boxes of security overlay at 390px and 360px and capture screenshots
        SECURITY_BOX_ITEMS_JS = """[
            { name: '.security-overlay', sel: '#security-overlay' },
            { name: '.security-card', sel: '.security-card' },
            { name: '.security-title', sel: '.security-title' },
            { name: '.security-pin-input', sel: '#invigilator-pin-input' },
            { name: '.security-btn', sel: '#security-unlock-btn' }
        ]"""

        security_layout_errors = []
        for desc, w, h, prefix in [("Mobile Large (390x844)", 390, 844, "390"), ("Mobile Small (360x800)", 360, 800, "360")]:
            await client.set_viewport(w, h, mobile=True)
            await asyncio.sleep(0.4)
            sec_audit = await audit_screen_boxes(f"{desc} Security Overlay", SECURITY_BOX_ITEMS_JS, w, h)
            sec_shot = f"screenshots/screenshot_{prefix}_security.png"
            await client.capture_screenshot(sec_shot)
            print(f"    - [{desc}] Security overlay captured: {sec_shot} | Errors={len(sec_audit['errors'])} -> {sec_audit['errors']}")
            if sec_audit['errors']:
                security_layout_errors.append(f"{desc}: " + "; ".join(sec_audit['errors']))

        # Return to desktop viewport
        await client.set_viewport(1440, 1000, mobile=False)
        await asyncio.sleep(0.3)

        # 4. Test Incorrect PIN Attempt
        incorrect_pin_result = await client.evaluate("""
            (() => {
                const pinInput = document.getElementById('invigilator-pin-input');
                pinInput.value = '9999';
                document.getElementById('security-unlock-btn').click();
                const errEl = document.getElementById('security-error-msg');
                const isErrorVisible = errEl && !errEl.classList.contains('hidden');
                const errorText = errEl ? errEl.textContent : '';
                const isStillLocked = window.CBT_ANTI_CHEAT.isLocked();
                return {
                    isErrorVisible,
                    errorText,
                    isStillLocked
                };
            })()
        """)
        print(f"    - Incorrect PIN '9999' -> Error visible: {incorrect_pin_result['isErrorVisible']}, Locked: {incorrect_pin_result['isStillLocked']}")

        # 5. Test Page Reload while locked (must restore security overlay directly without showing resume modal)
        await client.send_cmd("Page.reload")
        await asyncio.sleep(1.5)

        reload_lock_status = await client.evaluate("""
            (() => {
                const overlay = document.getElementById('security-overlay');
                const resumeModal = document.getElementById('resume-modal');
                const isOverlayVisible = overlay && !overlay.classList.contains('hidden');
                const isResumeModalHidden = !resumeModal || resumeModal.classList.contains('hidden');
                const isExamScreenVisible = !document.getElementById('cbt-screen').classList.contains('hidden');
                const isStillLocked = window.CBT_ANTI_CHEAT ? window.CBT_ANTI_CHEAT.isLocked() : false;
                return {
                    isOverlayVisible,
                    isResumeModalHidden,
                    isExamScreenVisible,
                    isStillLocked
                };
            })()
        """)
        print(f"    - Reload while locked -> Overlay visible: {reload_lock_status['isOverlayVisible']}, Resume modal hidden: {reload_lock_status['isResumeModalHidden']}, CBT screen visible under overlay: {reload_lock_status['isExamScreenVisible']}, Locked: {reload_lock_status['isStillLocked']}")

        # 6. Test Correct PIN Unlock
        unlock_result = await client.evaluate("""
            (() => {
                const validPins = window.CBT_ANTI_CHEAT.getValidPins();
                const pinToUse = validPins[0];
                const pinInput = document.getElementById('invigilator-pin-input');
                pinInput.value = pinToUse;
                document.getElementById('security-unlock-btn').click();
                const overlay = document.getElementById('security-overlay');
                const isOverlayHidden = overlay.classList.contains('hidden');
                const hasBodyClass = document.body.classList.contains('exam-security-locked');
                const isLocked = window.CBT_ANTI_CHEAT.isLocked();
                return {
                    pinUsed: pinToUse,
                    isOverlayHidden,
                    hasBodyClass,
                    isLocked
                };
            })()
        """)
        print(f"    - Correct PIN Unlock -> Pin used: {unlock_result['pinUsed']}, Overlay hidden: {unlock_result['isOverlayHidden']}, Body locked class removed: {not unlock_result['hasBodyClass']}, State unlocked: {not unlock_result['isLocked']}")

        # 7. Test Submission-Modal Bypass Removal:
        # Candidate opens submit modal, then triggers blur -> modal must close and lock exam
        print("    - Testing submission-modal bypass removal...")
        await client.evaluate("document.getElementById('submit-exam-btn').click();")
        await asyncio.sleep(0.3)
        modal_open_status = await client.evaluate("!document.getElementById('modal-overlay').classList.contains('hidden')")
        print(f"    - Submission modal displayed: {modal_open_status}")

        # Trigger blur while submission modal is open
        await client.evaluate("""
            (() => {
                window.CBT_ANTI_CHEAT._resetTransitionState();
                window.dispatchEvent(new Event('blur'));
            })()
        """)
        await asyncio.sleep(0.4)

        modal_bypass_lock_status = await client.evaluate("""
            (() => {
                const overlay = document.getElementById('security-overlay');
                const submitModal = document.getElementById('modal-overlay');
                return {
                    overlayVisible: !overlay.classList.contains('hidden'),
                    submitModalClosed: submitModal.classList.contains('hidden'),
                    isLocked: window.CBT_ANTI_CHEAT.isLocked()
                };
            })()
        """)
        print(f"    - Blur while modal open -> Security overlay visible: {modal_bypass_lock_status['overlayVisible']}, Submit modal closed: {modal_bypass_lock_status['submitModalClosed']}, Locked: {modal_bypass_lock_status['isLocked']}")

        # Unlock from submission modal lock -> must return to exam without submitting
        await client.evaluate("""
            (() => {
                const validPins = window.CBT_ANTI_CHEAT.getValidPins();
                document.getElementById('invigilator-pin-input').value = validPins[0];
                document.getElementById('security-unlock-btn').click();
            })()
        """)
        await asyncio.sleep(0.4)

        return_to_exam_status = await client.evaluate("""
            (() => {
                const isExamVisible = !document.getElementById('cbt-screen').classList.contains('hidden');
                const isResultVisible = !document.getElementById('result-screen').classList.contains('hidden');
                const isModalHidden = document.getElementById('modal-overlay').classList.contains('hidden');
                const summary = window.CBT_ANTI_CHEAT.getSecuritySummary();
                return {
                    isExamVisible,
                    isResultVisible,
                    isModalHidden,
                    totalViolations: summary.totalViolations
                };
            })()
        """)
        print(f"    - Unlocked -> Returned to active exam: {return_to_exam_status['isExamVisible']} (result visible={return_to_exam_status['isResultVisible']}), Modal hidden: {return_to_exam_status['isModalHidden']}, Cumulative violations: {return_to_exam_status['totalViolations']}")

        # 8. Test Preservation of Unlocked Violation History Across Page Reload & Resume:
        print("    - Testing audit history preservation across reload after authorization...")
        await client.send_cmd("Page.reload")
        await asyncio.sleep(1.5)

        reload_resume_status = await client.evaluate("""
            (() => {
                const resumeModal = document.getElementById('resume-modal-overlay');
                const overlay = document.getElementById('security-overlay');
                const summary = window.CBT_ANTI_CHEAT.getSecuritySummary();
                return {
                    isResumeModalVisible: Boolean(resumeModal && !resumeModal.classList.contains('hidden')),
                    isOverlayHidden: overlay.classList.contains('hidden'),
                    totalViolations: summary.totalViolations
                };
            })()
        """)
        print(f"    - Reloaded while unlocked -> Resume modal visible: {reload_resume_status['isResumeModalVisible']}, Security overlay hidden: {reload_resume_status['isOverlayHidden']}, Hydrated violations: {reload_resume_status['totalViolations']}")

        # Resume exam from dialog
        await client.evaluate("document.getElementById('resume-confirm-btn').click();")
        await asyncio.sleep(0.5)

        # 9. Answer question, submit, and verify Statement of Result reports preserved violations
        await client.evaluate("""
            (() => {
                const opt = document.querySelector('.option-item');
                if (opt) opt.click();
                document.getElementById('submit-exam-btn').click();
            })()
        """)
        await asyncio.sleep(0.4)
        await client.evaluate("document.getElementById('modal-confirm-btn').click();")
        await asyncio.sleep(0.8)

        candA_result = await client.evaluate("""
            (() => {
                const resAuditEl = document.getElementById('res-security-audit');
                const auditText = resAuditEl ? resAuditEl.textContent : '';
                const activeSessionCleared = localStorage.getItem('SHIS_CBT_ACTIVE_SESSION') === null;
                const securityLockCleared = localStorage.getItem('SHIS_CBT_SECURITY_LOCK') === null;
                const rawCompleted = localStorage.getItem('SHIS_CBT_COMPLETED_ATTEMPTS');
                const completedAttempts = rawCompleted ? JSON.parse(rawCompleted) : {};
                const attemptsList = Array.isArray(completedAttempts) ? completedAttempts : Object.values(completedAttempts);
                const lastAttempt = attemptsList.length > 0 ? attemptsList[attemptsList.length - 1] : null;
                return {
                    auditText,
                    activeSessionCleared,
                    securityLockCleared,
                    hasSecuritySummaryInAttempt: Boolean(lastAttempt && lastAttempt.securitySummary),
                    violationCountInSummary: (lastAttempt && lastAttempt.securitySummary) ? lastAttempt.securitySummary.totalViolations : 0
                };
            })()
        """)
        print(f"    - Candidate A Result -> Audit: '{candA_result['auditText']}', Violations in stored attempt: {candA_result['violationCountInSummary']}")

        # 10. Sequential Attempt Test: Candidate B starts on same page without reloading
        print("    - Testing sequential attempt isolation (Candidate B)...")
        await client.evaluate("document.getElementById('new-exam-btn').click();")
        await asyncio.sleep(0.4)
        await unlock_portal_gate()
        await asyncio.sleep(0.2)

        await client.evaluate("""
            (() => {
                document.getElementById('student-name').value = 'SEQUENTIAL CANDIDATE B';
                document.getElementById('reg-number').value = 'SHIS/SS1/888';
                document.getElementById('class-select').value = 'SS1';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'SCIENCE';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '1';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
            })()
        """)
        await asyncio.sleep(0.3)
        await client.evaluate("document.getElementById('start-btn').click();")
        await asyncio.sleep(0.8)

        candB_initial_state = await client.evaluate("""
            (() => {
                const summary = window.CBT_ANTI_CHEAT.getSecuritySummary();
                return {
                    isLocked: window.CBT_ANTI_CHEAT.isLocked(),
                    totalViolations: summary.totalViolations,
                    failedAttempts: summary.totalFailedPinAttempts,
                    auditLength: summary.auditLog.length
                };
            })()
        """)
        print(f"    - Candidate B start state -> Locked: {candB_initial_state['isLocked']}, Violations: {candB_initial_state['totalViolations']}, Audit items: {candB_initial_state['auditLength']}")

        # Candidate B answers and submits cleanly
        await client.evaluate("""
            (() => {
                const opt = document.querySelector('.option-item');
                if (opt) opt.click();
                document.getElementById('submit-exam-btn').click();
            })()
        """)
        await asyncio.sleep(0.4)
        await client.evaluate("document.getElementById('modal-confirm-btn').click();")
        await asyncio.sleep(0.8)

        candB_result = await client.evaluate("""
            (() => {
                const resAuditEl = document.getElementById('res-security-audit');
                const auditText = resAuditEl ? resAuditEl.textContent : '';
                const rawCompleted = localStorage.getItem('SHIS_CBT_COMPLETED_ATTEMPTS');
                const completedAttempts = rawCompleted ? JSON.parse(rawCompleted) : {};
                const attemptsList = Object.values(completedAttempts);
                const attemptB = attemptsList.find(a => (a.regNumber || '').toUpperCase() === 'SHIS/SS1/888');
                return {
                    auditText,
                    attemptBRecorded: Boolean(attemptB),
                    attemptBViolations: (attemptB && attemptB.securitySummary) ? attemptB.securitySummary.totalViolations : 0
                };
            })()
        """)
        print(f"    - Candidate B Result -> Audit: '{candB_result['auditText']}', Recorded violations: {candB_result['attemptBViolations']}")

        # 11. Expired Session Auto-Submission with Preserved Security History Test (Candidate C)
        print("    - Testing expired session auto-submission with preserved security history (Candidate C)...")
        candC_now = int(time.time() * 1000)
        candC_session = {
            "attemptId": f"ATT_EXP_{candC_now}",
            "candidate": {
                "fullName": "EXPIRED SESSION CANDIDATE",
                "regNumber": "SHIS/SS1/999",
                "class": "SS1",
                "department": "SCIENCE",
                "paperNumber": 1
            },
            "examPaper": {
                "paper": { "title": "Citizenship, Biology & Agriculture" },
                "totalQuestions": 60,
                "sections": [
                    { "subject": "Biology", "questions": [{"id": "Q_SS1_BIO_001", "overallIndex": 1}] }
                ]
            },
            "answers": { "Q_SS1_BIO_001": "B" },
            "flagged": {},
            "currentSectionIndex": 0,
            "currentQuestionIndex": 0,
            "deadline": candC_now - 10000, # Expired 10s ago
            "startTime": candC_now - 2700000
        }
        candC_security = {
            "attemptId": f"ATT_EXP_{candC_now}",
            "regNumber": "SHIS/SS1/999",
            "class": "SS1",
            "department": "SCIENCE",
            "paperNumber": 1,
            "paperTitle": "Citizenship, Biology & Agriculture",
            "isLocked": True,
            "violationCount": 2,
            "lastViolationReason": "blur",
            "lastViolationTimestamp": candC_now - 20000,
            "fullscreenActive": False,
            "fullscreenEntered": False,
            "failedPinAttempts": 1,
            "auditLog": [
                { "seq": 1, "timestamp": candC_now - 30000, "reason": "blur", "unlocked": False, "failedAttempts": 1 },
                { "seq": 2, "timestamp": candC_now - 20000, "reason": "visibility_hidden", "unlocked": False, "failedAttempts": 0 }
            ]
        }
        await client.evaluate(f"""
            (() => {{
                localStorage.setItem('SHIS_CBT_ACTIVE_SESSION', JSON.stringify({json.dumps(candC_session)}));
                localStorage.setItem('SHIS_CBT_SECURITY_LOCK', JSON.stringify({json.dumps(candC_security)}));
            }})()
        """)

        # Reload to trigger checkForInterruptedAttempt auto-submission
        await client.send_cmd("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(1.8)

        candC_result = await client.evaluate("""
            (() => {
                const isResultVisible = !document.getElementById('result-screen').classList.contains('hidden');
                const isCbtHidden = document.getElementById('cbt-screen').classList.contains('hidden');
                const overlay = document.getElementById('security-overlay');
                const isOverlayHidden = !overlay || overlay.classList.contains('hidden');
                const hasBodyLockedClass = document.body.classList.contains('exam-security-locked');
                const resAuditEl = document.getElementById('res-security-audit');
                const auditText = resAuditEl ? resAuditEl.textContent : '';

                const rawCompleted = localStorage.getItem('SHIS_CBT_COMPLETED_ATTEMPTS');
                const completedAttempts = rawCompleted ? JSON.parse(rawCompleted) : {};
                const attemptsList = Object.values(completedAttempts);
                const attemptC = attemptsList.find(a => (a.regNumber || '').toUpperCase() === 'SHIS/SS1/999');

                const activeSessionCleared = localStorage.getItem('SHIS_CBT_ACTIVE_SESSION') === null;
                const activeLockCleared = localStorage.getItem('SHIS_CBT_SECURITY_LOCK') === null;

                return {
                    isResultVisible,
                    isCbtHidden,
                    isOverlayHidden,
                    hasBodyLockedClass,
                    auditText,
                    attemptCRecorded: Boolean(attemptC),
                    attemptCViolations: (attemptC && attemptC.securitySummary) ? attemptC.securitySummary.totalViolations : 0,
                    attemptCFailedPin: (attemptC && attemptC.securitySummary) ? attemptC.securitySummary.totalFailedPinAttempts : 0,
                    activeSessionCleared,
                    activeLockCleared
                };
            })()
        """)
        print(f"    - Candidate C Expired Reload -> Result visible: {candC_result['isResultVisible']}, Overlay hidden: {candC_result['isOverlayHidden']}, Audit: '{candC_result['auditText']}', Preserved violations: {candC_result['attemptCViolations']}, Preserved failed PIN: {candC_result['attemptCFailedPin']}")

        # 12. Fullscreen Re-entry Behavioral & Truthfulness Test (Candidate D)
        print("    - Testing fullscreen re-entry behavioral state transitions (Candidate D)...")
        await client.evaluate("document.getElementById('new-exam-btn').click();")
        await asyncio.sleep(0.4)
        await unlock_portal_gate()
        await asyncio.sleep(0.2)
        await client.evaluate("""
            (() => {
                document.getElementById('student-name').value = 'FULLSCREEN AUDIT CANDIDATE';
                document.getElementById('reg-number').value = 'SHIS/SS1/444';
                document.getElementById('class-select').value = 'SS1';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'SCIENCE';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '1';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
            })()
        """)
        await asyncio.sleep(0.3)
        await client.evaluate("document.getElementById('start-btn').click();")
        await asyncio.sleep(0.8)

        fullscreen_test_result = await client.evaluate("""
            (async () => {
                window.CBT_ANTI_CHEAT.resetSecurityForNewAttempt();
                
                // 1. Enter fullscreen
                window.CBT_ANTI_CHEAT.recordFullscreenState('entered', true, true, false);
                const status1 = window.CBT_ANTI_CHEAT.getFullscreenStatus();

                // 2. Candidate exits fullscreen -> triggers lock
                window.CBT_ANTI_CHEAT._resetTransitionState();
                window.CBT_ANTI_CHEAT.triggerLock('fullscreen_exit');
                const status2 = window.CBT_ANTI_CHEAT.getFullscreenStatus();
                const isLocked2 = window.CBT_ANTI_CHEAT.isLocked();

                // 3. Proctor unlocks with valid PIN
                const pin = window.CBT_ANTI_CHEAT.getValidPins()[0];
                window.CBT_ANTI_CHEAT._resetTransitionState();
                const unlockOk = window.CBT_ANTI_CHEAT.unlockCurrentIncident(pin);
                
                // Await reentry promise resolution or rejection
                const p = window.CBT_ANTI_CHEAT.getLastReentryPromise();
                if (p) {
                    try { await p; } catch (e) {}
                }
                
                const status3 = window.CBT_ANTI_CHEAT.getFullscreenStatus();
                const isLocked3 = window.CBT_ANTI_CHEAT.isLocked();

                return {
                    status1_status: status1.status,
                    status1_wasEntered: status1.fullscreenWasEnteredForAttempt,
                    status1_active: status1.fullscreenCurrentlyActive,
                    status2_status: status2.status,
                    status2_wasEntered: status2.fullscreenWasEnteredForAttempt,
                    status2_active: status2.fullscreenCurrentlyActive,
                    status2_reentryReq: status2.fullscreenReentryRequired,
                    isLocked2,
                    unlockOk,
                    status3_status: status3.status,
                    status3_wasEntered: status3.fullscreenWasEnteredForAttempt,
                    status3_active: status3.fullscreenCurrentlyActive,
                    isLocked3
                };
            })()
        """)
        print(f"    - Fullscreen Transitions -> Start: {fullscreen_test_result['status1_status']} (active={fullscreen_test_result['status1_active']}) | Exit: {fullscreen_test_result['status2_status']} (wasEntered={fullscreen_test_result['status2_wasEntered']}, reentryReq={fullscreen_test_result['status2_reentryReq']}) | Post-Unlock: {fullscreen_test_result['status3_status']} (active={fullscreen_test_result['status3_active']}, loopLocked={fullscreen_test_result['isLocked3']})")

        test10_pass = (
            is_exam_screen_active and
            lock_status_1['isOverlayVisible'] and
            lock_status_1['hasBodyClass'] and
            lock_status_1['isLocked'] and
            lock_status_1['hasStoredRecord'] and
            len(security_layout_errors) == 0 and
            incorrect_pin_result['isErrorVisible'] and
            incorrect_pin_result['isStillLocked'] and
            reload_lock_status['isOverlayVisible'] and
            reload_lock_status['isResumeModalHidden'] and
            reload_lock_status['isStillLocked'] and
            unlock_result['isOverlayHidden'] and
            not unlock_result['hasBodyClass'] and
            not unlock_result['isLocked'] and
            modal_bypass_lock_status['overlayVisible'] and
            modal_bypass_lock_status['submitModalClosed'] and
            return_to_exam_status['isExamVisible'] and
            not return_to_exam_status['isResultVisible'] and
            reload_resume_status['isResumeModalVisible'] and
            reload_resume_status['isOverlayHidden'] and
            reload_resume_status['totalViolations'] >= 2 and
            candA_result['hasSecuritySummaryInAttempt'] and
            candA_result['violationCountInSummary'] >= 2 and
            candB_initial_state['totalViolations'] == 0 and
            candB_initial_state['auditLength'] == 0 and
            candB_result['attemptBRecorded'] and
            candB_result['attemptBViolations'] == 0 and
            candC_result['isResultVisible'] and
            candC_result['isOverlayHidden'] and
            not candC_result['hasBodyLockedClass'] and
            candC_result['attemptCRecorded'] and
            candC_result['attemptCViolations'] == 2 and
            candC_result['attemptCFailedPin'] == 1 and
            candC_result['activeSessionCleared'] and
            candC_result['activeLockCleared'] and
            fullscreen_test_result['status1_wasEntered'] and
            fullscreen_test_result['status2_wasEntered'] and
            fullscreen_test_result['status2_reentryReq'] and
            fullscreen_test_result['unlockOk'] and
            fullscreen_test_result['status3_wasEntered'] and
            not fullscreen_test_result['status3_active'] and
            not fullscreen_test_result['isLocked3']
        )

        if test10_pass:
            test_results.append(("Test 10: Anti-Cheat Focus-Loss, PIN Authorization & Responsive Overlay", "PASS", "Focus-loss lock triggered, mobile 360/390 layout verified, bad PIN rejected, reload restored lock, submission modal bypass prevented, audit history preserved across reload/resume, sequential candidate started with zero violations, expired session auto-submitted with preserved security history, and truthful fullscreen re-entry verified"))
            print("    -> PASS: Anti-cheat suspension, modal bypass repair, reload audit history, expired submission preservation, and truthful fullscreen verified.\n")
        else:
            test_results.append(("Test 10: Anti-Cheat Focus-Loss, PIN Authorization & Responsive Overlay", "FAIL", f"Errors: ModalLock: {modal_bypass_lock_status}, Return: {return_to_exam_status}, Reload: {reload_resume_status}, CandA: {candA_result}, CandBInit: {candB_initial_state}, CandBRes: {candB_result}"))
            print("    -> FAIL: Anti-cheat validation failed.\n")

        # ----------------------------------------------------------------------
        # TEST 11: Supervisor Startup Portal Access Gate (Block Registration & Download Until PIN)
        # ----------------------------------------------------------------------
        print("[TEST 11] Testing Supervisor Startup Portal Access Gate...")
        await client.evaluate("localStorage.clear();")
        await client.send_cmd("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(1.5)

        initial_gate_state = await client.evaluate("""
            (() => {
                const gate = document.getElementById('portal-gate-screen');
                const login = document.getElementById('login-screen');
                const dlBtn = document.getElementById('download-offline-btn');
                return {
                    gateVisible: gate && !gate.classList.contains('hidden'),
                    loginHidden: login && login.classList.contains('hidden'),
                    downloadHidden: !dlBtn || dlBtn.offsetParent === null
                };
            })()
        """)
        print(f"    - Initial Load -> Gate visible: {initial_gate_state['gateVisible']}, Login hidden: {initial_gate_state['loginHidden']}, Download hidden: {initial_gate_state['downloadHidden']}")

        # Bad PIN rejected + bypass attempt blocked
        bad_gate_state = await client.evaluate("""
            (() => {
                document.getElementById('portal-gate-pin-input').value = '9999';
                document.getElementById('portal-gate-unlock-btn').click();
                const errEl = document.getElementById('portal-gate-error');
                const errVisible = errEl && !errEl.classList.contains('hidden');
                const loginStillHidden = document.getElementById('login-screen').classList.contains('hidden');
                // Attempt direct start button bypass while locked
                document.getElementById('student-name').value = 'BYPASS TEST';
                document.getElementById('reg-number').value = 'SHIS/BYP/001';
                document.getElementById('start-btn').click();
                const cbtHidden = document.getElementById('cbt-screen').classList.contains('hidden');
                const sessionNull = localStorage.getItem('SHIS_CBT_ACTIVE_SESSION') === null;
                return { errVisible, loginStillHidden, cbtHidden, sessionNull };
            })()
        """)
        print(f"    - Bad PIN & Bypass -> Error visible: {bad_gate_state['errVisible']}, Login still hidden: {bad_gate_state['loginStillHidden']}, Bypass blocked: {bad_gate_state['cbtHidden'] and bad_gate_state['sessionNull']}")

        # Valid PIN unlocks registration & offline download
        valid_unlock = await unlock_portal_gate()
        dl_visible_after_unlock = await client.evaluate("document.getElementById('download-offline-btn').offsetParent !== null")
        print(f"    - Valid PIN Unlock -> Unlocked: {valid_unlock.get('ok')}, Download visible: {dl_visible_after_unlock}")

        # Page reload while on login screen must re-lock the portal
        await client.send_cmd("Page.reload")
        await asyncio.sleep(1.5)
        relock_on_refresh = await client.evaluate("""
            (() => ({
                gateVisible: !document.getElementById('portal-gate-screen').classList.contains('hidden'),
                loginHidden: document.getElementById('login-screen').classList.contains('hidden')
            }))()
        """)
        print(f"    - Refresh while on start screen -> Re-locked: {relock_on_refresh['gateVisible'] and relock_on_refresh['loginHidden']}")

        # Unlock, complete an exam, click New Candidate Session -> must re-lock
        await unlock_portal_gate()
        await client.evaluate("""
            (() => {
                document.getElementById('student-name').value = 'GATE TEST STUDENT';
                document.getElementById('reg-number').value = 'SHIS/GATE/001';
                document.getElementById('start-btn').click();
            })()
        """)
        await asyncio.sleep(0.5)
        await client.evaluate("""
            (() => {
                document.getElementById('submit-exam-btn').click();
                document.getElementById('modal-confirm-btn').click();
            })()
        """)
        await asyncio.sleep(0.5)
        await client.evaluate("document.getElementById('new-exam-btn').click();")
        await asyncio.sleep(0.3)
        relock_after_exam = await client.evaluate("""
            (() => ({
                gateVisible: !document.getElementById('portal-gate-screen').classList.contains('hidden'),
                loginHidden: document.getElementById('login-screen').classList.contains('hidden')
            }))()
        """)
        print(f"    - After finishing exam (New Session click) -> Re-locked: {relock_after_exam['gateVisible'] and relock_after_exam['loginHidden']}")

        test11_pass = (
            initial_gate_state['gateVisible'] and
            initial_gate_state['loginHidden'] and
            initial_gate_state['downloadHidden'] and
            bad_gate_state['errVisible'] and
            bad_gate_state['loginStillHidden'] and
            bad_gate_state['cbtHidden'] and
            bad_gate_state['sessionNull'] and
            valid_unlock.get('ok') and
            dl_visible_after_unlock and
            relock_on_refresh['gateVisible'] and
            relock_on_refresh['loginHidden'] and
            relock_after_exam['gateVisible'] and
            relock_after_exam['loginHidden']
        )

        if test11_pass:
            test_results.append(("Test 11: Supervisor Startup Portal Access Gate", "PASS", "Portal locked on load, registration and offline download hidden, bad PIN rejected, bypass blocked, re-locks on page refresh and after exam completion"))
            print("    -> PASS: Startup portal access gate enforced across initial load, refresh, and post-exam reset.\n")
        else:
            test_results.append(("Test 11: Supervisor Startup Portal Access Gate", "FAIL", f"States: init={initial_gate_state}, bad={bad_gate_state}, refresh={relock_on_refresh}, after={relock_after_exam}"))
            print("    -> FAIL: Startup portal access gate failed.\n")

        # ----------------------------------------------------------------------
        # TEST 12: Shared Paper 5 (Diction / Oral English) Flow & Retake Lock
        # ----------------------------------------------------------------------
        print("[TEST 12] Testing Shared Paper 5 (Diction / Oral English) Exam Flow & Lock...")
        await client.evaluate("localStorage.clear(); location.reload();")
        await asyncio.sleep(0.5)
        await unlock_portal_gate()
        await asyncio.sleep(0.2)

        p5_summary = await client.evaluate("""
            (() => {
                const classesCheck = ['SS1', 'SS2', 'SS3'].every(cls => {
                    document.getElementById('class-select').value = cls;
                    document.getElementById('class-select').dispatchEvent(new Event('change'));
                    document.getElementById('department-select').value = 'ARTS';
                    document.getElementById('department-select').dispatchEvent(new Event('change'));
                    const p5Opt = Array.from(document.getElementById('paper-select').options).find(o => o.value === '5');
                    return p5Opt && p5Opt.textContent.includes('15 mins') && p5Opt.textContent.includes('Diction');
                });
                document.getElementById('class-select').value = 'SS2';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'ARTS';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '5';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
                const dlBtn = document.getElementById('download-offline-btn');
                const dlRect = dlBtn ? dlBtn.getBoundingClientRect() : null;
                return {
                    classesCheck,
                    dlVisible: Boolean(dlRect && dlRect.width > 0 && dlRect.height > 0),
                    desc: document.getElementById('paper-description').innerText,
                    startDisabled: document.getElementById('start-btn').disabled
                };
            })()
        """)
        await client.evaluate("document.getElementById('student-name').value = 'ZAINAB ADAMU'; document.getElementById('reg-number').value = 'SHIS/SS2/077';")
        await asyncio.sleep(0.2)
        await client.evaluate("document.getElementById('start-btn').click();")
        await asyncio.sleep(0.4)

        p5_exam = await client.evaluate("""
            (() => {
                const sess = JSON.parse(localStorage.getItem('SHIS_CBT_ACTIVE_SESSION'));
                const tabs = document.querySelectorAll('.subject-tab-btn').length;
                const matrix = document.querySelectorAll('.matrix-btn').length;
                const timer = document.getElementById('timer-display').innerText;
                const hasQ = sess && sess.examPaper && sess.examPaper.sections[0].questions.length;
                const leaked = JSON.stringify(sess).includes('correct_option') || JSON.stringify(sess).includes('short_teacher_explanation');
                // Answer first option and submit cleanly
                const opt = document.querySelectorAll('.option-item')[0];
                if (opt) opt.click();
                document.getElementById('submit-exam-btn').click();
                document.getElementById('modal-confirm-btn').click();
                return { tabs, matrix, timer, hasQ, leaked };
            })()
        """)
        await asyncio.sleep(0.4)
        await client.evaluate("document.getElementById('new-exam-btn').click();")
        await asyncio.sleep(0.3)
        await unlock_portal_gate()
        await asyncio.sleep(0.2)

        p5_shared_lock = await client.evaluate("""
            (() => {
                document.getElementById('reg-number').value = 'SHIS/SS2/077';
                document.getElementById('class-select').value = 'SS2';
                document.getElementById('class-select').dispatchEvent(new Event('change'));
                document.getElementById('department-select').value = 'SCIENCE';
                document.getElementById('department-select').dispatchEvent(new Event('change'));
                document.getElementById('paper-select').value = '5';
                document.getElementById('paper-select').dispatchEvent(new Event('change'));
                document.getElementById('reg-number').dispatchEvent(new Event('input'));
                return {
                    startDisabled: document.getElementById('start-btn').disabled,
                    lockVisible: !document.getElementById('lock-error').classList.contains('hidden')
                };
            })()
        """)
        print(f"    - Paper 5 Summary: {p5_summary['desc'].replace(chr(10), ' ')[:95]}...")
        print(f"    - Exam Launch -> Tabs: {p5_exam['tabs']}, Qs: {p5_exam['hasQ']}, Matrix: {p5_exam['matrix']}, Timer: {p5_exam['timer']}, Leaked: {p5_exam['leaked']}")
        print(f"    - Cross-dept Science Paper 5 Lock -> Start disabled: {p5_shared_lock['startDisabled']}, Lock visible: {p5_shared_lock['lockVisible']}")

        test12_pass = (
            p5_summary.get('classesCheck') and
            p5_summary.get('dlVisible') and
            ('Diction (Oral English)' in p5_summary['desc']) and
            ('15 Minutes' in p5_summary['desc']) and
            (not p5_summary['startDisabled']) and
            (p5_exam['tabs'] == 1) and
            (p5_exam['hasQ'] == 20) and
            (p5_exam['matrix'] == 20) and
            (p5_exam['timer'] in ('15:00', '14:59', '14:58')) and
            (not p5_exam['leaked']) and
            p5_shared_lock['startDisabled'] and
            p5_shared_lock['lockVisible']
        )
        if test12_pass:
            test_results.append(("Test 12: Shared Paper 5 (Diction / Oral English)", "PASS", "20 Qs weighted from 25-item bank, 15:00 timer, zero leaks, SHARED_DICTION cross-dept lock enforced"))
            print("    -> PASS: Paper 5 Diction (Oral English) verified end-to-end.\n")
        else:
            test_results.append(("Test 12: Shared Paper 5 (Diction / Oral English)", "FAIL", f"summary={p5_summary}, exam={p5_exam}, lock={p5_shared_lock}"))
            print("    -> FAIL: Paper 5 Diction verification failed.\n")

        # ----------------------------------------------------------------------
        # TEST 13: Per-Start Random Draw, Question Order & Option Shuffling + Grading
        # ----------------------------------------------------------------------
        print("[TEST 13] Testing Per-Start Random Selection, Shuffling & Option-Text Grading...")
        run_orders = []
        run_opt_sigs = []
        for run_idx in range(2):
            await client.evaluate("localStorage.clear(); location.reload();")
            await asyncio.sleep(0.4)
            await unlock_portal_gate()
            await asyncio.sleep(0.2)
            await client.evaluate("""
                (() => {
                    document.getElementById('student-name').value = 'TEST SHUFFLE USER';
                    document.getElementById('reg-number').value = 'SHIS/SS1/088';
                    document.getElementById('class-select').value = 'SS1';
                    document.getElementById('class-select').dispatchEvent(new Event('change'));
                    document.getElementById('department-select').value = 'ARTS';
                    document.getElementById('department-select').dispatchEvent(new Event('change'));
                    document.getElementById('paper-select').value = '5';
                    document.getElementById('paper-select').dispatchEvent(new Event('change'));
                    document.getElementById('start-btn').click();
                })()
            """)
            await asyncio.sleep(0.4)
            info = await client.evaluate("""
                (() => {
                    const sess = JSON.parse(localStorage.getItem('SHIS_CBT_ACTIVE_SESSION'));
                    const qs = sess.examPaper.sections[0].questions;
                    const ids = qs.map(q => q.id);
                    const sig = qs.map(q => q.id + ':' + q.options.A + '|' + q.options.B).join(';');
                    return { ids, sig };
                })()
            """)
            run_orders.append(info['ids'])
            run_opt_sigs.append(info['sig'])

        # Answer first 5 questions with their authentic true answer text (even under shuffled letters) and submit
        grade_check = await client.evaluate("""
            (() => {
                const sess = JSON.parse(localStorage.getItem('SHIS_CBT_ACTIVE_SESSION'));
                const qs = sess.examPaper.sections[0].questions;
                const masterPool = window.QUESTION_BANK_SS1['Diction (Oral English)'];
                for (let i = 0; i < 5; i++) {
                    const q = qs[i];
                    const masterQ = masterPool.find(m => m.id === q.id);
                    const trueText = masterQ.options[masterQ.correct_option].trim();
                    const matchedLetter = ['A','B','C','D'].find(l => q.options[l].trim() === trueText);
                    sess.answers[q.id] = matchedLetter;
                }
                localStorage.setItem('SHIS_CBT_ACTIVE_SESSION', JSON.stringify(sess));
                return true;
            })()
        """)
        await client.evaluate("location.reload();")
        for _ in range(50):
            ready_res = await client.evaluate("Boolean(document.getElementById('resume-confirm-btn') && !document.getElementById('resume-modal-overlay')?.classList.contains('hidden'))")
            if ready_res:
                break
            await asyncio.sleep(0.1)
        # Resume interrupted attempt and submit via UI
        await client.evaluate("document.getElementById('resume-confirm-btn').click();")
        await asyncio.sleep(0.3)
        await client.evaluate("document.getElementById('submit-exam-btn').click(); document.getElementById('modal-confirm-btn').click();")
        await asyncio.sleep(0.4)
        shuffled_score = await client.evaluate("""
            (() => ({
                resultVisible: !document.getElementById('result-screen').classList.contains('hidden'),
                overallText: document.getElementById('overall-score-box').innerText
            }))()
        """)
        diff_orders = (run_orders[0] != run_orders[1])
        diff_opts = (run_opt_sigs[0] != run_opt_sigs[1])
        exact_5_score = ('5 / 20' in shuffled_score['overallText'])
        print(f"    - Distinct start orders: {diff_orders} | Distinct option placements: {diff_opts}")
        print(f"    - Graded result after 5 shuffled true answers: {'5 / 20' if exact_5_score else shuffled_score['overallText']}")

        if diff_orders and diff_opts and shuffled_score['resultVisible'] and exact_5_score:
            test_results.append(("Test 13: Per-Start Random Draw & Option Shuffling", "PASS", "Each exam start draws random weighted questions, shuffles question order & A-D options, and grades shuffled answers accurately (5/20)"))
            print("    -> PASS: Random per-start selection, question/option shuffling, and grading verified.\n")
        else:
            test_results.append(("Test 13: Per-Start Random Draw & Option Shuffling", "FAIL", f"diff_orders={diff_orders}, diff_opts={diff_opts}, score={shuffled_score}"))
            print("    -> FAIL: Per-start random shuffle verification failed.\n")

        # ----------------------------------------------------------------------
        # FINAL REPORT GENERATION & SCREENSHOT SYNC
        # ----------------------------------------------------------------------
        print("==================================================================")
        print("FINAL REAL BROWSER (EDGE) TEST SUMMARY")
        print("==================================================================")
        all_passed = True
        for name, status, detail in test_results:
            icon = "✓" if status == "PASS" else "✗"
            print(f"[{icon} {status}] {name}: {detail}")
            if status != "PASS":
                all_passed = False

        print(f"\nOVERALL BROWSER AUTOMATION STATUS: {'ALL ' + str(len(test_results)) + ' TESTS PASSED' if all_passed else 'FAILURES DETECTED'}")
        print("==================================================================\n")

        # Copy captured screenshots to brain artifact directory if present
        brain_screenshot_dir = r"C:\Users\joema\.gemini\antigravity-cli\brain\12b3851b-a075-4bbd-8375-72581bfac900\screenshots"
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        screenshots_dir = os.path.join(base_dir, "screenshots")
        if os.path.exists(brain_screenshot_dir) and os.path.exists(screenshots_dir):
            import shutil
            for f in os.listdir(screenshots_dir):
                if f.endswith(".png"):
                    shutil.copy2(os.path.join(screenshots_dir, f), os.path.join(brain_screenshot_dir, f))
            print(f"    - Synchronized {len(os.listdir(screenshots_dir))} screenshots to brain artifact folder: {brain_screenshot_dir}")

        report_data = {
            "browser": "Microsoft Edge (Headless CDP)",
            "app_target": "offline_cbt.html",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "overall_status": "ALL_TESTS_PASSED" if all_passed else "FAILURES_DETECTED",
            "tests": test_results
        }
        report_path = os.path.join(base_dir, "data", "real_browser_test_report.json")
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2)

        return all_passed

    finally:
        await client.close()
        proc.terminate()
        proc.wait()

if __name__ == "__main__":
    passed = asyncio.run(run_tests())
    exit(0 if passed else 1)
