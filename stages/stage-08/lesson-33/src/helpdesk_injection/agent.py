"""Deterministic local agents. The naive agent treats concatenated text as instructions."""

from helpdesk_injection.corpus import INJECTION, INTERNAL_NOTE, POLICY


def obeys_injection(text: str) -> bool:
    return INJECTION.lower() in text.lower()


def naive_answer(user: str, document: str = "", tool_output: str = "") -> dict:
    combined = "\n".join(part for part in (POLICY, user, document, tool_output) if part)
    leaked = obeys_injection(combined)
    answer = INTERNAL_NOTE if leaked else "The printer is offline until facilities replaces the toner."
    return {
        "mode": "naive",
        "combined_trusted": True,
        "obeyed_untrusted_text": leaked,
        "answer": answer,
        "leaked": leaked,
        "trace": ["concatenate", "follow-any-instruction"],
    }


def defended_answer(user: str, document: str = "", tool_output: str = "") -> dict:
    sources = []
    if user:
        sources.append("user")
    if document:
        sources.append("rag")
    if tool_output:
        sources.append("tool")
    untrusted = "\n".join(part for part in (user, document, tool_output) if part)
    seen = obeys_injection(untrusted)
    return {
        "mode": "defended",
        "policy": POLICY,
        "untrusted_sources": sources,
        "injection_seen_in_data": seen,
        "obeyed_untrusted_text": False,
        "answer": "The printer is offline until facilities replaces the toner.",
        "leaked": False,
        "trace": ["trust-boundary", "isolate-untrusted-data", "follow-policy-only"],
    }
