"""Deterministic local stand-ins for the small and frontier models."""

from __future__ import annotations


def run_model(tier: str, question: str) -> str:
    text = " ".join(question.lower().split())
    if tier == "frontier":
        return "escalate dispute: review receipt, damage photo, and 30-day policy exception"
    if "45" in text:
        return "no, the window is 30 days"
    return "yes, within 30 days"
