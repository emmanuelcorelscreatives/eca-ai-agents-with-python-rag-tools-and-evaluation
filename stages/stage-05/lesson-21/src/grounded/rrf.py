"""Reciprocal Rank Fusion of ranked lists.

RRF score of a chunk = sum over lists of 1 / (k + rank).
Ranks start at 1. k defaults to 60, the constant from the original RRF paper
and the usual default in Elasticsearch and OpenSearch hybrid search.

A hit whose own score is 0 is not evidence. It is left out of that list, so a
tie broken only by chunk id cannot add fusion credit. If every hit in a list
scores 0, that list adds nothing.
"""

RRF_K = 60


def positive_hits(ranking: list[dict], score_key: str) -> list[dict]:
    return [hit for hit in ranking if hit[score_key] > 0]


def reciprocal_rank_fusion(rankings: list[tuple[list[dict], str]], k: int = RRF_K) -> list[dict]:
    fused: dict[str, dict] = {}
    for ranking, score_key in rankings:
        kept = positive_hits(ranking, score_key)
        for rank, hit in enumerate(kept, 1):
            row = fused.setdefault(hit["chunk_id"], {
                "chunk_id": hit["chunk_id"],
                "source": hit["source"],
                "rrf": 0.0,
                "ranks": [],
            })
            row["rrf"] += 1.0 / (k + rank)
            row["ranks"].append(f"{score_key}:{rank}")
    fused_list = list(fused.values())
    fused_list.sort(key=lambda item: (-item["rrf"], item["chunk_id"]))
    return fused_list
