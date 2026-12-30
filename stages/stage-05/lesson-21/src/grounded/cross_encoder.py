"""Cross-encoder style reranker over a short candidate list.

A bi-encoder, and the Lesson 14 fusion step, scores the query and a chunk
separately and then compares those scores. A cross-encoder reads the query
and the chunk together, so it can tell a passage that answers the question
from a passage that only repeats the question's words.

This lab uses a deterministic pair scorer, not a learned cross-encoder.
It is a simplified stand-in. A production system would replace pair_score()
with a cross-encoder model, such as a local sentence-transformers
CrossEncoder, and keep the same candidate cutoff and the same sort.

pair_score =
    shared content terms
    + 4 if the query asks permission and the chunk states a permission decision
    - 3 if the query asks permission and the chunk only says a request was logged

The reranker never sees a chunk that the role filter already removed, and it
never adds a chunk that was outside the candidate list.
"""

import re

STOP = {
    "a", "an", "the", "to", "of", "for", "on", "in", "is", "are", "do", "does",
    "can", "may", "and", "or", "be", "by", "from", "with", "should", "which",
}

PERMISSION_CUES = ("can", "allowed", "may")
DECISION_PHRASES = (
    "not admitted",
    "cannot",
    "must use",
    "use the guest",
    "instead",
)


def tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower().replace("wi-fi", "wifi"))
    return ["visitor" if word == "visitors" else word for word in words]


def content_terms(text: str) -> set[str]:
    return {word for word in tokens(text) if word not in STOP}


def asks_permission(query: str) -> bool:
    words = set(tokens(query))
    if "allowed" in words:
        return True
    return "can" in words and ("join" in words or "visitor" in words)


def states_decision(text: str) -> bool:
    lowered = text.lower()
    return any(phrase in lowered for phrase in DECISION_PHRASES)


def pair_score(query: str, text: str) -> dict:
    shared = sorted(content_terms(query) & content_terms(text))
    score = float(len(shared))
    permission = asks_permission(query)
    decision = states_decision(text)
    logged_only = permission and "logged" in tokens(text) and not decision
    if permission and decision:
        score += 4.0
    if logged_only:
        score -= 3.0
    return {
        "shared": shared,
        "permission_question": permission,
        "decision": decision,
        "logged_only": logged_only,
        "pair_score": score,
    }


def rerank(query: str, candidates: list[dict], chunks: list[dict]) -> list[dict]:
    by_id = {chunk["chunk_id"]: chunk for chunk in chunks}
    rows = []
    for rank, hit in enumerate(candidates, 1):
        chunk = by_id[hit["chunk_id"]]
        detail = pair_score(query, chunk["text"])
        row = dict(hit)
        row["candidate_rank"] = rank
        row["text"] = chunk["text"]
        row.update(detail)
        rows.append(row)
    rows.sort(key=lambda item: (-item["pair_score"], item["candidate_rank"], item["chunk_id"]))
    return rows
