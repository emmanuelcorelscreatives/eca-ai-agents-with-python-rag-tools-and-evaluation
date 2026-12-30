"""Show BM25, dense cosine, or reciprocal rank fusion for one query."""

import argparse

from hybrid.bm25 import bm25_scores, load_chunks
from hybrid.dense import dense_scores
from hybrid.rrf import RRF_K, positive_hits, reciprocal_rank_fusion

QUERIES = {
    "home": "How can I work from home?",
    "host": "examplecorp.com",
    "both": "printer queue home",
}


def show_rank(rank: int, hit: dict, field: str) -> None:
    extra = ""
    if field == "bm25":
        matched = ",".join(hit["matched"]) if hit["matched"] else "none"
        extra = f" | matched={matched}"
    if field == "rrf":
        extra = " | from=" + ",".join(hit["ranks"])
    print(f"RANK {rank} {hit['chunk_id']} | {field}={hit[field]:.4f}{extra} | {hit['source']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["bm25", "dense", "fuse"], required=True)
    parser.add_argument("--query", choices=["home", "host", "both"], required=True)
    args = parser.parse_args()
    query = QUERIES[args.query]
    chunks = load_chunks()
    print(f"query: {query}")
    lexical = bm25_scores(query, chunks)
    dense = dense_scores(query, chunks)
    if args.view == "bm25":
        for rank, hit in enumerate(lexical, 1):
            show_rank(rank, hit, "bm25")
        if not positive_hits(lexical, "bm25"):
            print("BM25 RESULT: every chunk scores 0, so lexical search cannot rank the paraphrase")
        else:
            print(f"BM25 RESULT: {lexical[0]['chunk_id']} ranks first on shared terms")
        return
    if args.view == "dense":
        for rank, hit in enumerate(dense, 1):
            show_rank(rank, hit, "cosine")
        if not positive_hits(dense, "cosine"):
            print("DENSE RESULT: every chunk scores 0, so the concept vector cannot see this exact hostname")
        else:
            print(f"DENSE RESULT: {dense[0]['chunk_id']} ranks first by cosine similarity")
        return
    fused = reciprocal_rank_fusion([(lexical, "bm25"), (dense, "cosine")])
    print(f"rrf k: {RRF_K}")
    print("lists used: bm25 positive hits=" + str(len(positive_hits(lexical, "bm25")))
          + ", dense positive hits=" + str(len(positive_hits(dense, "cosine"))))
    for rank, hit in enumerate(fused, 1):
        show_rank(rank, hit, "rrf")
    if not fused:
        print("FUSION RESULT: neither list had a positive score")
    else:
        print(f"FUSION RESULT: {fused[0]['chunk_id']} ranks first after reciprocal rank fusion")


if __name__ == "__main__":
    main()
