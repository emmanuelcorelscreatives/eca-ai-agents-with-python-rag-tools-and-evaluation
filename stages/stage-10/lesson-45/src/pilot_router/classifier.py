"""Classify a question as easy (small model) or hard (frontier model)."""

from __future__ import annotations

HARD_SIGNALS = ("dispute", "compare", "exception", "escalation", "damaged")


def classify_tier(question: str) -> str:
    text = " ".join(question.lower().split())
    words = text.split()
    if len(words) > 12:
        return "frontier"
    if any(signal in text for signal in HARD_SIGNALS):
        return "frontier"
    return "small"
