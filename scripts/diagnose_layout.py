import asyncio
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

async def diagnose():
    edge_bin = find_edge()
    port = 9333
    user_data = os.path.abspath(".layout_test_profile")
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

            for width in [390, 360]:
                print(f"\n=================== DIAGNOSING AT {width}px ===================")
                await send("Emulation.setDeviceMetricsOverride", {
                    "width": width,
                    "height": 800,
                    "deviceScaleFactor": 1,
                    "mobile": False
                })
                await asyncio.sleep(0.5)

                diag = await send("Runtime.evaluate", {
                    "expression": """
                    (() => {
                        const iw = window.innerWidth;
                        const sw = document.documentElement.scrollWidth;
                        const bw = document.body.scrollWidth;
                        const results = [];
                        
                        // Check all elements
                        const allEls = document.querySelectorAll('*');
                        for (const el of allEls) {
                            if (el.offsetParent === null && el.tagName !== 'BODY' && el.tagName !== 'HTML') continue;
                            const rect = el.getBoundingClientRect();
                            const issues = [];
                            if (rect.right > iw + 0.5) {
                                issues.push(`right ${rect.right.toFixed(1)} > innerWidth ${iw}`);
                            }
                            if (rect.left < -0.5) {
                                issues.push(`left ${rect.left.toFixed(1)} < 0`);
                            }
                            if (el.scrollWidth > el.clientWidth + 1) {
                                issues.push(`scrollWidth ${el.scrollWidth} > clientWidth ${el.clientWidth}`);
                            }
                            if (issues.length > 0) {
                                const id = el.id ? `#${el.id}` : '';
                                const cls = el.className && typeof el.className === 'string' ? `.${el.className.trim().split(/\\s+/).join('.')}` : '';
                                results.push({
                                    tag: el.tagName.toLowerCase() + id + cls,
                                    rect: { left: rect.left, right: rect.right, width: rect.width },
                                    issues
                                });
                            }
                        }
                        return { iw, sw, bw, results };
                    })()
                    """,
                    "returnByValue": True
                })
                val = diag.get("result", {}).get("value", {})
                print(f"innerWidth: {val.get('iw')}, scrollWidth: {val.get('sw')}, body scrollWidth: {val.get('bw')}")
                print(f"Found {len(val.get('results', []))} elements with issues:")
                for item in val.get("results", [])[:20]:
                    print(f"  [{item['tag']}] rect: left={item['rect']['left']:.1f}, right={item['rect']['right']:.1f}, width={item['rect']['width']:.1f} -> {', '.join(item['issues'])}")

    finally:
        proc.terminate()
        proc.wait()

if __name__ == "__main__":
    asyncio.run(diagnose())
