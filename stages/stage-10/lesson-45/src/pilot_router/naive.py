"""Naive baseline: send every question straight to the frontier model."""

from __future__ import annotations

from pilot_router.pricing import FRONTIER_MODEL, TIER_COST

QUESTIONS = [
    "Can I get a refund after 45 days?",
    "Can I get a refund within 30 days?",
    "What is the refund window?",
    "Handle a damaged item dispute with a policy exception.",
]

total = 0.0
for index, question in enumerate(QUESTIONS, start=1):
    cost = TIER_COST["frontier"]
    total = round(total + cost, 3)
    print(f"REQUEST {index}: MODEL {FRONTIER_MODEL} COST ${cost:.3f}")
print(f"TOTAL SPEND: ${total:.3f}")
print("ROUTER: none")
print("BUDGET ALERTS: none")
