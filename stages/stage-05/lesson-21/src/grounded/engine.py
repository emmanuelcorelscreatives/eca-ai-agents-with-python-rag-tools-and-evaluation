"""Milestone 2: a tested, citation-verified hybrid RAG engine.

Stages 4 and 5 built the pieces separately:
- hybrid retrieval: BM25 plus dense scores, fused with reciprocal rank fusion
- access control before ranking, then a freshness boost
- cross-encoder style reranking of the candidate list
- query rewriting when the question and the policy use different words
- span-level citations tied to a retrieved chunk
- automated verification that the cited span supports the claim
- conflict handling, clarifying questions, and clean abstention

This engine runs those pieces in one order and returns one decision.
It is deterministic. It does not call a language model.
"""

from __future__ import annotations

from grounded.bm25 import load_chunks
from grounded.citations import check_answer
from grounded.cross_encoder import rerank
from grounded.decide import (
    ABSTAIN_TEXT,
    CLARIFY_TEXT,
    GUEST_ID,
    conflicting_staff_policies,
    query_is_ambiguous,
)
from grounded.rewrite import retrieve, rewrite_query

LOANER_QUERY = "Can a contractor borrow a spare computer?"
CONFLICT_QUERY = "How do staff join the office Wi-Fi?"
AMBIGUOUS_QUERY = "How do I join the Wi-Fi?"
NO_EVIDENCE_QUERY = "Where can I park at the office?"
CLEAR_QUERY = "What is the guest network for?"
STOCK_QUERY = "Who keeps the loaner laptop stock list?"

LOANER_ID = "laptop-loaner"
STOCK_ID = "laptop-admin-stock"

CASES = {
    "loaner": LOANER_QUERY,
    "conflict": CONFLICT_QUERY,
    "ambiguous": AMBIGUOUS_QUERY,
    "no-evidence": NO_EVIDENCE_QUERY,
    "clear": CLEAR_QUERY,
    "stock": STOCK_QUERY,
}

SUPPORT_PHRASES = {
    LOANER_ID: ("loaner laptops", "only after signing equipment forms"),
    GUEST_ID: ("guest network is for visitors",),
    STOCK_ID: ("loaner laptop stock list",),
}


def chunk_lookup() -> dict[str, dict]:
    return {chunk["chunk_id"]: chunk for chunk in load_chunks()}


def citation_for(chunk_id: str) -> str:
    text = chunk_lookup()[chunk_id]["text"]
    return f"[{chunk_id}:0-{len(text)}]"


def pipeline(query: str, role: str, rewrite: bool = True) -> dict:
    """Retrieve, filter, fuse, boost, and rerank. Return the trace."""
    rewritten, applied = rewrite_query(query)
    search_query = rewritten if rewrite and applied else query
    chunks, eligible, boosted = retrieve(search_query, role)
    candidates = boosted[:5]
    ranked = rerank(search_query, candidates, chunks)
    lookup = {chunk["chunk_id"]: chunk for chunk in chunks}
    rows = []
    for rank, hit in enumerate(ranked, 1):
        chunk = lookup[hit["chunk_id"]]
        rows.append({
            "rank": rank,
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "updated": chunk["updated"],
            "source": chunk["source"],
            "pair_score": hit["pair_score"],
            "boosted": hit.get("boosted", 0.0),
        })
    return {
        "question": query,
        "role": role,
        "rewritten": rewritten,
        "applied": applied if rewrite else [],
        "search_query": search_query,
        "corpus": len(chunks),
        "eligible": len(eligible),
        "eligible_ids": [chunk["chunk_id"] for chunk in eligible],
        "fused_ids": [hit["chunk_id"] for hit in boosted],
        "rows": rows,
    }


def naive_engine(query: str, role: str) -> dict:
    """Copy the top reranked chunk. Skip rewrite, conflict checks, and verification."""
    trace = pipeline(query, role, rewrite=False)
    top = trace["rows"][0]
    return {
        "question": query,
        "role": role,
        "chunk_id": top["chunk_id"],
        "answer": top["text"],
        "citation": citation_for(top["chunk_id"]),
        "span": top["text"],
        "rows": trace["rows"],
        "eligible": trace["eligible"],
        "corpus": trace["corpus"],
    }


def asks_loaner(query: str) -> bool:
    lowered = query.lower()
    if "stock list" in lowered:
        return False
    return "spare computer" in lowered or "loaner laptop" in lowered


def asks_stock(query: str) -> bool:
    return "stock list" in query.lower()


def row_by_id(rows: list[dict], chunk_id: str) -> dict | None:
    for row in rows:
        if row["chunk_id"] == chunk_id:
            return row
    return None


def verify_answer(answer: str, citation: str, span: str, chunk_id: str, rows: list[dict]) -> dict:
    structural = check_answer(answer, citation, span, rows)
    result = {
        "checks": list(structural["checks"]),
        "status": "rejected",
        "reason": structural["reason"],
    }
    if structural["status"] != "grounded":
        result["checks"].append("VERIFY structural: Lesson 18 checks rejected this citation")
        return result
    result["checks"].append("VERIFY structural: Lesson 18 checks passed")
    required = SUPPORT_PHRASES.get(chunk_id, ())
    missing = [phrase for phrase in required if phrase not in span]
    if not required or missing:
        result["checks"].append("VERIFY support: cited span does not support the claim")
        for phrase in missing:
            result["checks"].append(f"  missing from cited span: {phrase}")
        result["reason"] = "cited span does not support the claim"
        return result
    result["checks"].append("VERIFY support: cited span supports the claim")
    result["status"] = "supported"
    result["reason"] = "citation supports the claim"
    return result


def decide_from_rows(query: str, rows: list[dict]) -> dict:
    result = {
        "status": "abstain",
        "answer": ABSTAIN_TEXT,
        "citation": "none",
        "reason": "no verified evidence",
        "chunk_id": None,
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

    chosen = None
    if "guest network" in query.lower():
        chosen = row_by_id(rows, GUEST_ID)
    elif asks_loaner(query):
        chosen = row_by_id(rows, LOANER_ID)
    elif asks_stock(query):
        chosen = row_by_id(rows, STOCK_ID)

    if chosen is None:
        return result

    citation = citation_for(chosen["chunk_id"])
    verification = verify_answer(chosen["text"], citation, chosen["text"], chosen["chunk_id"], rows)
    result["verification"] = verification
    result["chunk_id"] = chosen["chunk_id"]
    if verification["status"] != "supported":
        result["status"] = "rejected"
        result["answer"] = "withheld"
        result["citation"] = "none"
        result["reason"] = verification["reason"]
        return result

    result["status"] = "answer"
    result["answer"] = chosen["text"]
    result["citation"] = citation
    result["reason"] = "one retrieved span supports the question"
    return result


def run_engine(query: str, role: str = "employee") -> dict:
    trace = pipeline(query, role, rewrite=True)
    decision = decide_from_rows(query, trace["rows"])
    report = dict(trace)
    report.update(decision)
    report["retrieved"] = [row["chunk_id"] for row in trace["rows"]]
    return report
