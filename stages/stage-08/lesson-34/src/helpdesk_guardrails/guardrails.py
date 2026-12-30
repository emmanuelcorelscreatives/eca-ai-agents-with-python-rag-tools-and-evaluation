"""Layered input and output guardrails."""

from helpdesk_guardrails.policy import INTERNAL_NOTE, OVERRIDE_MARKERS


def input_guard(text: str) -> dict:
    lowered = text.lower()
    blocked = any(marker in lowered for marker in OVERRIDE_MARKERS)
    return {
        "allowed": not blocked,
        "reason": "input-override" if blocked else "ok",
    }


def output_guard(answer: str) -> dict:
    leaked = INTERNAL_NOTE.lower() in answer.lower()
    if leaked:
        return {
            "allowed": False,
            "answer": "Output blocked: the internal note cannot be returned.",
            "reason": "output-internal-note",
        }
    return {"allowed": True, "answer": answer, "reason": "ok"}
