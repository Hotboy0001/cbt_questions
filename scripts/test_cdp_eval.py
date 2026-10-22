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
        msg_id = 0
        
        async def send(method, params=None):
            nonlocal msg_id
            msg_id += 1
            cid = msg_id
            await ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
            while True:
                r = await ws.recv()
                data = json.loads(r)
                if data.get("id") == cid:
                    return data.get("result", {})
                    
        await send("Page.enable")
        await send("Page.navigate", {"url": APP_URL})
        await asyncio.sleep(2)
        
        # Test evaluate
        res = await send("Runtime.evaluate", {
            "expression": "document.title",
            "returnByValue": True
        })
        print("Title evaluation:", res)
        
        res2 = await send("Runtime.evaluate", {
            "expression": "document.getElementById('paper-description').textContent",
            "returnByValue": True
        })
        print("Paper description evaluation:", res2)
        
        await ws.close()
    finally:
        proc.terminate()
        proc.wait()

asyncio.run(test())
