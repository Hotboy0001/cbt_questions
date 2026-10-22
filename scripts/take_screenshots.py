import asyncio
import base64
import json
import os
import subprocess
import time
import urllib.request
import websockets

EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe")
]

def find_edge():
    for p in EDGE_PATHS:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("Microsoft Edge executable not found.")

async def capture_screenshots(suffix="current"):
    os.makedirs("screenshots", exist_ok=True)
    edge_bin = find_edge()
    port = 9334
    user_data = os.path.abspath(".screenshot_profile")
    cmd = [
        edge_bin,
        "--headless=new",
        f"--remote-debugging-port={port}",
        f"--user-data-dir={user_data}",
        "--no-first-run",
        "--no-default-browser-check"
    ]
    proc = subprocess.Popen(cmd)
    time.sleep(1.5)

    try:
        req = urllib.request.urlopen(f"http://127.0.0.1:{port}/json")
        pages = json.loads(req.read().decode())
        ws_url = pages[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url) as ws:
            msg_id = 0
            async def send(method, params=None):
                nonlocal msg_id
                msg_id += 1
                payload = {"id": msg_id, "method": method, "params": params or {}}
                await ws.send(json.dumps(payload))
                while True:
                    raw = await ws.recv()
                    data = json.loads(raw)
                    if data.get("id") == msg_id:
                        return data.get("result", {})

            file_url = "file:///" + os.path.abspath("index.html").replace("\\", "/")
            await send("Page.navigate", {"url": file_url})
            await asyncio.sleep(1.0)

            for w, h in [(360, 800), (390, 844)]:
                await send("Emulation.setDeviceMetricsOverride", {
                    "width": w,
                    "height": h,
                    "deviceScaleFactor": 2,
                    "mobile": True
                })
                await asyncio.sleep(0.5)

                # Capture screenshot
                shot = await send("Page.captureScreenshot", {"format": "png"})
                img_data = base64.b64decode(shot["data"])
                filename = f"screenshots/screenshot_{w}_{suffix}.png"
                with open(filename, "wb") as f:
                    f.write(img_data)
                print(f"Captured {filename} ({len(img_data)} bytes)")

                # Measure bounding rects of key elements
                metrics = await send("Runtime.evaluate", {
                    "expression": """
                    (() => {
                        const targets = [
                            '.app-header',
                            '.header-container',
                            '.school-titles',
                            '.school-titles h1',
                            '.school-titles h2',
                            '.login-wrapper',
                            '.login-heading h2',
                            '#paper-select',
                            '#paper-description',
                            '#start-btn'
                        ];
                        const iw = window.innerWidth;
                        const data = {};
                        targets.forEach(sel => {
                            const el = document.querySelector(sel);
                            if (el) {
                                const r = el.getBoundingClientRect();
                                data[sel] = {
                                    left: r.left,
                                    right: r.right,
                                    width: r.width,
                                    overflows: r.right > iw || r.left < 0
                                };
                            }
                        });
                        return { iw, data };
                    })()
                    """,
                    "returnByValue": True
                })
                val = metrics.get("result", {}).get("value", {})
                print(f"Metrics at {w}px:")
                for sel, m in val.get("data", {}).items():
                    print(f"  {sel}: left={m['left']:.1f}, right={m['right']:.1f}, width={m['width']:.1f}, overflows={m['overflows']}")

    finally:
        proc.terminate()
        proc.wait()

if __name__ == "__main__":
    asyncio.run(capture_screenshots("initial"))
