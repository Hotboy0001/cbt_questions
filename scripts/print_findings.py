import json

with open('scripts/audit_findings.json', 'r', encoding='utf-8') as f:
    findings = json.load(f)['findings']

for idx, f in enumerate(findings):
    q1 = f['q1']
    q2 = f['q2']
    ratio = f['ratio']
    cls = f['classification']
    reason = f['reason']
    print(f"{idx+1:02d}. [{ratio} | {cls}] {q1['id']} ({q1['class']} {q1['subject']}) vs {q2['id']} ({q2['class']} {q2['subject']})")
    print(f"    Q1: {q1['text'][:70]}")
    print(f"    Q2: {q2['text'][:70]}")
    print(f"    Note: {reason}")
