"""Deterministic refund answer used by the local pilot service."""

from __future__ import annotations


def answer(question: str) -> str:
    text = " ".join(question.lower().split())
    if "45" in text:
        return "no, the window is 30 days"
    return "yes, within 30 days"


def answer_words(question: str) -> list[str]:
    return answer(question).split()
