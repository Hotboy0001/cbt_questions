import asyncio
import json
import subprocess
import time
import urllib.request
import websockets

EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
APP_URL = "file:///C:/Users/joema/cbt_questions_v2/offline_cbt.html"
PORT = 9222
USER_DATA_DIR = r"C:\Users\joema\cbt_questions_v2\.browser_test_profile"

async def test():
    proc = subprocess.Popen([
        EDGE_PATH,
        "--headless=new",
        f"--remote-debugging-port={PORT}",
        f"--user-data-dir={USER_DATA_DIR}"
    ])
    time.sleep(2)
    try:
        resp = urllib.request.urlopen(f"http://localhost:{PORT}/json/list")
        tabs = json.loads(resp.read().decode())
        ws = await websockets.connect(tabs[0]["webSocketDebuggerUrl"])
        
        async def call(method, params=None):
            msg = {"id": 1, "method": method, "params": params or {}}
            await ws.send(json.dumps(msg))
            r = await ws.recv()
            return json.loads(r)
        
        await call("Page.enable")
        await call("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(2)
        
        res = await call("Runtime.evaluate", {
            "expression": "document.getElementById('paper-description').innerText",
            "returnByValue": True
        })
        print("Paper description evaluation:", res)
        await ws.close()
    finally:
        proc.terminate()
        proc.wait()

asyncio.run(test())
