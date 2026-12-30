"""Rerank the Lesson 15 candidate list with a cross-encoder style pair score."""

import argparse

from rerank.access import allowed_for_role, denied_for_role
from rerank.bm25 import bm25_scores, load_chunks
from rerank.cross_encoder import pair_score, rerank
from rerank.dense import dense_scores
from rerank.freshness import AS_OF, apply_freshness
from rerank.rrf import reciprocal_rank_fusion

QUERIES = {
    "visitor": "Can visitors join the staff Wi-Fi?",
    "home": "How can I work from home?",
    "wifi": "office Wi-Fi staff",
}
CANDIDATE_K = 5


def candidates_for(query: str, role: str) -> tuple[list[dict], list[dict], list[dict]]:
    chunks = load_chunks()
    eligible = allowed_for_role(chunks, role)
    lexical = bm25_scores(query, eligible)
    dense = dense_scores(query, eligible)
    fused = reciprocal_rank_fusion([(lexical, "bm25"), (dense, "cosine")])
    boosted = apply_freshness(fused, eligible)
    return chunks, eligible, boosted


def show_candidates(rows: list[dict], chunks: list[dict]) -> None:
    lookup = {chunk["chunk_id"]: chunk for chunk in chunks}
    for rank, hit in enumerate(rows, 1):
        chunk = lookup[hit["chunk_id"]]
        print(
            f"CANDIDATE {rank} {hit['chunk_id']}"
            f" | boosted={hit['boosted']:.4f}"
            f" | rrf={hit['rrf']:.4f}"
            f" | updated={chunk['updated']}"
            f" | {chunk['text']}"
        )


def show_reranked(rows: list[dict]) -> None:
    for rank, hit in enumerate(rows, 1):
        shared = ",".join(hit["shared"]) if hit["shared"] else "none"
        print(
            f"RERANK {rank} {hit['chunk_id']}"
            f" | pair_score={hit['pair_score']:.1f}"
            f" | was_candidate={hit['candidate_rank']}"
            f" | shared={shared}"
            f" | decision={str(hit['decision']).lower()}"
            f" | logged_only={str(hit['logged_only']).lower()}"
            f" | {hit['text']}"
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["candidates", "pair", "rerank"], required=True)
    parser.add_argument("--role", choices=["employee", "contractor", "admin"], required=True)
    parser.add_argument("--query", choices=["visitor", "home", "wifi"], required=True)
    parser.add_argument("--top", type=int, default=CANDIDATE_K)
    args = parser.parse_args()

    query = QUERIES[args.query]
    chunks, eligible, boosted = candidates_for(query, args.role)
    denied = denied_for_role(chunks, args.role)
    shortlist = boosted[: args.top]

    print(f"query: {query}")
    print(f"role: {args.role}")
    print(f"corpus chunks: {len(chunks)}")
    print(f"eligible before ranking: {len(eligible)}")
    print("removed before ranking: " + (", ".join(c["chunk_id"] for c in denied) if denied else "none"))
    print(f"as of: {AS_OF.isoformat()}")
    print(f"candidate cutoff: top {args.top} after fusion and the freshness boost")

    if args.view == "candidates":
        show_candidates(shortlist, chunks)
        if shortlist:
            print(f"CANDIDATE RESULT: {shortlist[0]['chunk_id']} is first before reranking")
        else:
            print("CANDIDATE RESULT: no eligible candidate")
        return

    if args.view == "pair":
        lookup = {chunk["chunk_id"]: chunk for chunk in chunks}
        for hit in shortlist:
            chunk = lookup[hit["chunk_id"]]
            detail = pair_score(query, chunk["text"])
            shared = ",".join(detail["shared"]) if detail["shared"] else "none"
            print(
                f"PAIR {hit['chunk_id']}"
                f" | shared={shared}"
                f" | permission_question={str(detail['permission_question']).lower()}"
                f" | decision={str(detail['decision']).lower()}"
                f" | logged_only={str(detail['logged_only']).lower()}"
                f" | pair_score={detail['pair_score']:.1f}"
            )
        return

    print("candidate order before reranking:")
    show_candidates(shortlist, chunks)
    reranked = rerank(query, shortlist, chunks)
    print("order after cross-encoder reranking:")
    show_reranked(reranked)
    present = {hit["chunk_id"] for hit in reranked}
    leaked = [chunk["chunk_id"] for chunk in denied if chunk["chunk_id"] in present]
    if leaked:
        print("ACCESS RESULT: forbidden chunk entered the reranker: " + ", ".join(leaked))
    else:
        print("ACCESS RESULT: the reranker only saw chunks this role may read")
    outside = [hit["chunk_id"] for hit in reranked if hit["chunk_id"] not in {c["chunk_id"] for c in shortlist}]
    if outside:
        print("CANDIDATE RESULT: reranker added a chunk outside the shortlist")
    else:
        print("CANDIDATE RESULT: reranker only reordered the shortlist")
    if reranked:
        print(f"RERANK RESULT: {reranked[0]['chunk_id']} ranks first after reranking")


if __name__ == "__main__":
    main()
