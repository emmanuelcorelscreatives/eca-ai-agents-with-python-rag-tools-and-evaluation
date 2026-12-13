AI Agents with Python: RAG, Tools and Evaluation — Lesson 39: Validate Citation Existence and Support
Resource: citation_gate.py
Purpose: Runnable, self-contained evidence and claim example for the on-screen demonstration.

evidence = {
    "vpn-07": {
        "location": "Remote Access / VPN / section 2",
        "text": "To request VPN access, submit the Remote Access form.",
    },
    "vpn-08": {
        "location": "Remote Access / VPN / section 3",
        "text": "A manager must approve the VPN access request.",
    },
    "mail-04": {
        "location": "Messaging / Mailbox / section 1",
        "text": "Mailbox requests use the Messaging form.",
    },
}

claims = [
    {"text": "Request VPN access using the Remote Access form.",
     "source_ids": ["vpn-07"]},
    {"text": "VPN access is granted automatically.",
     "source_ids": ["vpn-07"]},
    {"text": "A manager must approve the VPN request.",
     "source_ids": ["vpn-99"]},
    {"text": "VPN access is granted automatically.",
     "source_ids": ["mail-04"]},
    {"text": "VPN access requests use the Remote Access form and need manager approval.",
     "source_ids": ["vpn-07", "vpn-08"]},
    {"text": "Requests are processed in one day.",
     "source_ids": []},
]


def check_membership(claims, evidence):
    problems = []
    for number, claim in enumerate(claims, start=1):
        ids = claim["source_ids"]
        if not ids:
            problems.append((number, None, "missing citation"))
        for sid in ids:
            if sid not in evidence:
                problems.append((number, sid, "unknown source ID"))
    return problems


for number, sid, reason in check_membership(claims, evidence):
    print(f"claim {number}: {sid or '-'}: {reason}")

for number, claim in enumerate(claims, start=1):
    ids = claim["source_ids"]
    if not ids or any(sid not in evidence for sid in ids):
        continue
    print(f"\nclaim {number}: {claim['text']}")
    for sid in ids:
        print(f"  {sid} | {evidence[sid]['location']}")
        print(f"  {evidence[sid]['text']}")


Verified course plan date: 2026-10-23