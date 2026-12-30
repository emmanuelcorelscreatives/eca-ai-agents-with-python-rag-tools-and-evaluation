"""Conflict handling, clarifying questions, and clean abstention.

Lessons 18 and 19 checked that a citation names an exact span and that
the cited span supports the claim. That is not enough when two retrieved
policies disagree, when the question does not say which policy applies,
or when no retrieved chunk has verified evidence.

This lab is deterministic. It does not call a language model.
Lesson 21 ships the tested citation-verified hybrid RAG engine.
"""

from __future__ import annotations

from grounded.bm25 import load_chunks
from grounded.rewrite import retrieve

CONFLICT_QUERY = "How do staff join the office Wi-Fi?"
AMBIGUOUS_QUERY = "How do I join the Wi-Fi?"
NO_EVIDENCE_QUERY = "Where can I park at the office?"
CLEAR_QUERY = "What is the guest network for?"

CURRENT_ID = "wifi-staff"
STALE_ID = "wifi-staff-2025"
GUEST_ID = "wifi-guest"

ABSTAIN_TEXT = "I don't have verified evidence."
CLARIFY_TEXT = "Are you staff, or a visitor?"

CASES = {
    "conflict": CONFLICT_QUERY,
    "ambiguous": AMBIGUOUS_QUERY,
    "no-evidence": NO_EVIDENCE_QUERY,
    "clear": CLEAR_QUERY,
}


def chunk_lookup() -> dict[str, dict]:
    return {chunk["chunk_id"]: chunk for chunk in load_chunks()}


def retrieved_rows(query: str, role: str, top: int = 5) -> list[dict]:
    lookup = chunk_lookup()
    _chunks, _eligible, boosted = retrieve(query, role)
    rows = []
    for rank, hit in enumerate(boosted[:top], 1):
        chunk = lookup[hit["chunk_id"]]
        rows.append({
            "rank": rank,
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "updated": chunk["updated"],
            "source": chunk["source"],
            "boosted": hit["boosted"],
        })
    return rows


def citation_for(chunk_id: str) -> str:
    text = chunk_lookup()[chunk_id]["text"]
    return f"[{chunk_id}:0-{len(text)}]"


def naive_conflict_answer(role: str = "employee") -> dict:
    """Pick the stale password policy because its wording matches the question."""
    rows = retrieved_rows(CONFLICT_QUERY, role)
    stale = next(row for row in rows if row["chunk_id"] == STALE_ID)
    return {
        "answer": stale["text"],
        "citation": citation_for(STALE_ID),
        "span": stale["text"],
        "chunk_id": STALE_ID,
    }


def query_is_ambiguous(query: str) -> bool:
    lowered = query.lower()
    asks_wifi = "wi-fi" in lowered or "wifi" in lowered
    names_audience = any(word in lowered for word in ("staff", "visitor", "guest"))
    return asks_wifi and "join" in lowered and not names_audience


def conflicting_staff_policies(rows: list[dict]) -> list[dict]:
    found = [row for row in rows if row["chunk_id"] in {CURRENT_ID, STALE_ID}]
    ids = {row["chunk_id"] for row in found}
    if ids == {CURRENT_ID, STALE_ID}:
        return found
    return []


def supporting_guest_row(query: str, rows: list[dict]) -> dict | None:
    if "guest network" not in query.lower():
        return None
    for row in rows:
        if row["chunk_id"] == GUEST_ID:
            return row
    return None


def decide(query: str, role: str = "employee") -> dict:
    rows = retrieved_rows(query, role)
    result = {
        "question": query,
        "role": role,
        "retrieved": [row["chunk_id"] for row in rows],
        "status": "abstain",
        "answer": ABSTAIN_TEXT,
        "citation": "none",
        "reason": "no verified evidence",
    }
    if query_is_ambiguous(query):
        result["status"] = "clarify"
        result["answer"] = CLARIFY_TEXT
        result["reason"] = "the question does not say staff or visitor"
        return result

    conflicts = conflicting_staff_policies(rows)
    if conflicts and "staff" in query.lower():
        result["status"] = "conflict"
        result["answer"] = "withheld"
        result["reason"] = "retrieved policies disagree"
        result["conflicts"] = [
            {
                "chunk_id": row["chunk_id"],
                "updated": row["updated"],
                "citation": citation_for(row["chunk_id"]),
                "text": row["text"],
            }
            for row in sorted(conflicts, key=lambda item: item["chunk_id"])
        ]
        return result

    guest = supporting_guest_row(query, rows)
    if guest is not None:
        result["status"] = "answer"
        result["answer"] = guest["text"]
        result["citation"] = citation_for(GUEST_ID)
        result["reason"] = "one retrieved span supports the question"
        return result

    return result
