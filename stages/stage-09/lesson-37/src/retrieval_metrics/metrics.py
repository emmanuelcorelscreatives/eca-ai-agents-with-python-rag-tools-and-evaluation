"""Retrieval metrics for a golden dataset.

Recall@K asks whether the relevant documents appear in the first K results.
MRR asks how high the first relevant document is ranked.
Context precision rewards relevant documents that appear early.
Context recall asks what share of the relevant documents were retrieved.
"""

from __future__ import annotations


def recall_at_k(ranked: list[str], relevant: list[str], k: int) -> float:
    if not relevant:
        return 0.0
    hits = set(ranked[:k]) & set(relevant)
    return len(hits) / len(relevant)


def reciprocal_rank(ranked: list[str], relevant: list[str]) -> float:
    relevant_set = set(relevant)
    for index, doc_id in enumerate(ranked, start=1):
        if doc_id in relevant_set:
            return 1.0 / index
    return 0.0


def context_precision(ranked: list[str], relevant: list[str], k: int) -> float:
    relevant_set = set(relevant)
    top = ranked[:k]
    hits = 0
    precision_sum = 0.0
    for index, doc_id in enumerate(top, start=1):
        if doc_id in relevant_set:
            hits += 1
            precision_sum += hits / index
    if hits == 0:
        return 0.0
    return precision_sum / hits


def context_recall(ranked: list[str], relevant: list[str], k: int) -> float:
    return recall_at_k(ranked, relevant, k)


def score_case(ranked: list[str], relevant: list[str], k: int = 3) -> dict:
    return {
        "recall_at_k": round(recall_at_k(ranked, relevant, k), 4),
        "mrr": round(reciprocal_rank(ranked, relevant), 4),
        "context_precision": round(context_precision(ranked, relevant, k), 4),
        "context_recall": round(context_recall(ranked, relevant, k), 4),
    }


def mean_scores(rows: list[dict]) -> dict:
    keys = ["recall_at_k", "mrr", "context_precision", "context_recall"]
    return {key: round(sum(row[key] for row in rows) / len(rows), 4) for key in keys}
