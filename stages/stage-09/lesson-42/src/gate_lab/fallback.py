"""Answer from a cached reply when the primary model API is unavailable."""

from __future__ import annotations


class ApiOutage(Exception):
    pass


def primary_answer(case_id: str, outage: bool) -> str:
    if outage:
        raise ApiOutage("primary model API unavailable")
    return "yes, within 30 days"


def answer_with_fallback(case_id: str, cached: dict, outage: bool) -> dict:
    try:
        answer = primary_answer(case_id, outage)
        return {"status": "ok", "source": "primary", "answer": answer}
    except ApiOutage:
        if case_id not in cached:
            return {"status": "failed", "source": "none", "answer": ""}
        return {"status": "degraded", "source": "cache", "answer": cached[case_id]}
