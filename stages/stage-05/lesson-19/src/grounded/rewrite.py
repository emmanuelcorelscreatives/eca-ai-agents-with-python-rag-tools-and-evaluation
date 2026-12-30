"""Deterministic query rewriting and multi-query expansion.

The user asks in everyday words. The policy uses different words.
A rewrite maps the user's wording onto the vocabulary of the documents,
then the same Lesson 16 pipeline retrieves again.

This lab uses a small replacement table, not a language model.
A production system would replace rewrite_query() with a local model or
an API call that proposes rewrites, and keep the role filter, retrieval,
multi-query fusion, and the diagnosis checklist.

Replacements for the spare-computer question:
- contractor -> temporary worker
- borrow -> receive
- spare computer -> loaner laptop

Multi-query expansion keeps the original query and adds the rewrite plus
a short policy-vocabulary query. Each query is retrieved separately.
The ranked lists are fused with reciprocal rank fusion, so a chunk that
one wording missed can still rise when another wording finds it.
"""

from grounded.access import allowed_for_role
from grounded.bm25 import bm25_scores, load_chunks
from grounded.dense import dense_scores
from grounded.freshness import apply_freshness
from grounded.rrf import reciprocal_rank_fusion

ORIGINAL = "Can a contractor borrow a spare computer?"
EXPECTED = "laptop-loaner"

REPLACEMENTS = (
    ("spare computer", "loaner laptop"),
    ("contractor", "temporary worker"),
    ("borrow", "receive"),
)

EXPANSIONS = {
    "spare": (
        ORIGINAL,
        "Can a temporary worker receive a loaner laptop?",
        "loaner laptop equipment form",
    ),
}


def rewrite_query(query: str) -> tuple[str, list[str]]:
    rewritten = query
    applied = []
    lowered = rewritten.lower()
    for source, target in REPLACEMENTS:
        if source in lowered:
            start = lowered.index(source)
            rewritten = rewritten[:start] + target + rewritten[start + len(source):]
            lowered = rewritten.lower()
            applied.append(f"{source} -> {target}")
    return rewritten, applied


def retrieve(query: str, role: str) -> tuple[list[dict], list[dict], list[dict]]:
    chunks = load_chunks()
    eligible = allowed_for_role(chunks, role)
    lexical = bm25_scores(query, eligible)
    dense = dense_scores(query, eligible)
    fused = reciprocal_rank_fusion([(lexical, "bm25"), (dense, "cosine")])
    boosted = apply_freshness(fused, eligible)
    return chunks, eligible, boosted


def fuse_query_lists(named_lists: list[tuple[str, list[dict]]]) -> list[dict]:
    fused: dict[str, dict] = {}
    for name, rows in named_lists:
        kept = [hit for hit in rows if hit.get("boosted", 0) > 0]
        for rank, hit in enumerate(kept, 1):
            row = fused.setdefault(hit["chunk_id"], {
                "chunk_id": hit["chunk_id"],
                "rrf": 0.0,
                "ranks": [],
            })
            row["rrf"] += 1.0 / (60 + rank)
            row["ranks"].append(f"{name}:{rank}")
    out = list(fused.values())
    out.sort(key=lambda item: (-item["rrf"], item["chunk_id"]))
    return out


def multi_query(role: str, key: str = "spare") -> tuple[list[tuple[str, str, list[dict]]], list[dict]]:
    runs = []
    for index, query in enumerate(EXPANSIONS[key], 1):
        _chunks, _eligible, boosted = retrieve(query, role)
        runs.append((f"q{index}", query, boosted))
    fused = fuse_query_lists([(name, rows) for name, _query, rows in runs])
    return runs, fused
