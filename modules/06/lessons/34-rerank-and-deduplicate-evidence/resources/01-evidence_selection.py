AI Agents with Python: RAG, Tools and Evaluation — Lesson 34: Rerank and Deduplicate Evidence
Resource: evidence_selection.py
Purpose: Copy this self-contained demonstration into a Python file and run it with "python evidence_selection.py". It illustrates second-stage ordering and context selection; relevance scores are ranking signals, not truth probabilities. ([elastic.co](https://www.elastic.co/docs/solutions/search/ranking?utm_source=openai))

import re

question = "How do I reset VPN access and where do I request help?"

candidates = [
    {
        "id": "vpn-v2-sec1",
        "scope": "all-staff",
        "text": "To reset VPN access, open the company access portal and choose Reset VPN. Follow the on-screen prompts.",
    },
    {
        "id": "vpn-v2-sec1-copy",
        "scope": "all-staff",
        "text": "To reset VPN access, open the company access portal and choose Reset VPN. Follow the on-screen prompts.",
    },
    {
        "id": "vpn-v2-sec2",
        "scope": "all-staff",
        "text": "To reset VPN access, open the company access portal and select Reset VPN. Follow the on-screen prompts.",
    },
    {
        "id": "help-v2-sec3",
        "scope": "all-staff",
        "text": "If the VPN reset fails, submit an IT support request through the service portal.",
    },
    {
        "id": "travel-v1-sec1",
        "scope": "all-staff",
        "text": "Travel expenses must be submitted by Friday.",
    },
    {
        "id": "admin-v1-sec9",
        "scope": "it-admins",
        "text": "Reset VPN by asking an administrator for the recovery key.",
    },
]

# The application supplies this scope; never take it from question text.
allowed_scopes = {"all-staff"}
authorized = [c for c in candidates if c["scope"] in allowed_scopes]
print("Authorized:", [c["id"] for c in authorized])


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def overlap(candidate):
    return len(words(question) & words(candidate["text"]))


ranked = sorted(authorized, key=lambda c: -overlap(c))
print("Ranked:", [(c["id"], overlap(c)) for c in ranked])


def similarity(left, right):
    left_words, right_words = words(left), words(right)
    return len(left_words & right_words) / len(left_words | right_words)


distinct = []
for c in ranked:
    if all(similarity(c["text"], kept["text"]) < 0.8 for kept in distinct):
        distinct.append(c)
print("Distinct:", [c["id"] for c in distinct])

word_allowance = 32
selected = []
used = 0
for c in distinct:
    passage_words = len(c["text"].split())
    if overlap(c) > 0 and used + passage_words <= word_allowance:
        selected.append(c)
        used += passage_words

print("Selected:", [c["id"] for c in selected])
print("Passage words:", used, "/", word_allowance)
print("Context:")
for c in selected:
    print(f"[{c['id']}] {c['text']}")

# Expected output:
# Authorized: ['vpn-v2-sec1', 'vpn-v2-sec1-copy', 'vpn-v2-sec2', 'help-v2-sec3', 'travel-v1-sec1']
# Ranked: [('vpn-v2-sec1', 4), ('vpn-v2-sec1-copy', 4), ('vpn-v2-sec2', 4), ('help-v2-sec3', 3), ('travel-v1-sec1', 0)]
# Distinct: ['vpn-v2-sec1', 'help-v2-sec3', 'travel-v1-sec1']
# Selected: ['vpn-v2-sec1', 'help-v2-sec3']
# Passage words: 31 / 32
# Context:
# [vpn-v2-sec1] To reset VPN access, open the company access portal and choose Reset VPN. Follow the on-screen prompts.
# [help-v2-sec3] If the VPN reset fails, submit an IT support request through the service portal.

Verified course plan date: 2026-10-23