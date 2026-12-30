"""Retrieval-failure diagnosis checklist.

When the right chunk is missing, do not guess. Check these causes in order:

1. corpus: is the expected chunk in the corpus at all?
2. access: did the role filter remove it before ranking?
3. vocabulary: does the original query share any content terms with it?
4. retrieved: is it absent from the original result list?
5. cutoff: was it retrieved, but dropped by the candidate cutoff?
6. lookalike: did another chunk share the user's words and take rank 1?
7. rewrite: does the rewritten query retrieve the expected chunk?

The first failing cause that explains the miss is the diagnosis.
A missing chunk is a recall problem. Reranking cannot repair it,
because the reranker only reorders chunks it receives.
"""

from grounded.access import allowed_for_role, denied_for_role
from grounded.bm25 import load_chunks, tokenize
from grounded.rewrite import EXPECTED, ORIGINAL, retrieve, rewrite_query

STOP = {
    "a", "an", "the", "to", "of", "for", "on", "in", "is", "are", "do", "does",
    "can", "may", "and", "or", "be", "by", "from", "with", "should", "which",
}


def content_terms(text: str) -> set[str]:
    return {word for word in tokenize(text) if word not in STOP}


def diagnose(role: str, expected: str = EXPECTED, query: str = ORIGINAL, top: int = 5) -> dict:
    chunks = load_chunks()
    by_id = {chunk["chunk_id"]: chunk for chunk in chunks}
    in_corpus = expected in by_id
    eligible_ids = {chunk["chunk_id"] for chunk in allowed_for_role(chunks, role)}
    denied_ids = [chunk["chunk_id"] for chunk in denied_for_role(chunks, role)]
    eligible = expected in eligible_ids

    _chunks, _eligible, original = retrieve(query, role)
    original_ids = [hit["chunk_id"] for hit in original]
    retrieved = expected in original_ids
    rank = original_ids.index(expected) + 1 if retrieved else None
    shortlist_ids = original_ids[:top]
    in_shortlist = expected in shortlist_ids

    shared = []
    if in_corpus:
        shared = sorted(content_terms(query) & content_terms(by_id[expected]["text"]))

    lookalike = original[0]["chunk_id"] if original else None
    lookalike_shared = []
    if lookalike and lookalike in by_id:
        lookalike_shared = sorted(content_terms(query) & content_terms(by_id[lookalike]["text"]))

    rewritten, applied = rewrite_query(query)
    _c, _e, rewritten_rows = retrieve(rewritten, role)
    rewritten_ids = [hit["chunk_id"] for hit in rewritten_rows]
    rewrite_rank = rewritten_ids.index(expected) + 1 if expected in rewritten_ids else None

    if not in_corpus:
        cause = "the expected chunk is not in the corpus"
    elif not eligible:
        cause = "the role filter removed the expected chunk before ranking"
    elif not retrieved and not shared:
        cause = "vocabulary mismatch"
    elif retrieved and not in_shortlist:
        cause = "the candidate cutoff dropped the expected chunk"
    elif retrieved and rank != 1:
        cause = "the expected chunk was retrieved but did not rank first"
    elif lookalike and lookalike != expected:
        cause = "a lookalike chunk ranked first"
    else:
        cause = "the expected chunk was retrieved"

    return {
        "query": query,
        "role": role,
        "expected": expected,
        "in_corpus": in_corpus,
        "eligible": eligible,
        "denied": denied_ids,
        "shared": shared,
        "retrieved": retrieved,
        "rank": rank,
        "top": top,
        "in_shortlist": in_shortlist,
        "original_ids": original_ids,
        "lookalike": lookalike,
        "lookalike_shared": lookalike_shared,
        "rewritten": rewritten,
        "applied": applied,
        "rewrite_rank": rewrite_rank,
        "cause": cause,
    }
