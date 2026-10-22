import subprocess
import urllib.request
import json
import time
import os

edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if not os.path.exists(edge_path):
    edge_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

print(f"Using browser: {edge_path}")
proc = subprocess.Popen([
    edge_path,
    "--headless=new",
    "--remote-debugging-port=9222",
    "--no-first-run",
    "--no-default-browser-check",
    "--user-data-dir=C:\\Users\\joema\\cbt_questions_v2\\.browser_test_profile"
])

time.sleep(2)
try:
    resp = urllib.request.urlopen("http://localhost:9222/json/version")
    ver_info = json.loads(resp.read().decode())
    print("CDP Connected successfully:", ver_info['Browser'])
finally:
    proc.terminate()
    proc.wait()
    print("Browser process terminated cleanly.")
