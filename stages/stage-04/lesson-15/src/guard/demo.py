"""Hybrid retrieval with a pre-retrieval role filter and a freshness boost."""

import argparse

from guard.access import allowed_for_role, denied_for_role
from guard.bm25 import bm25_scores, load_chunks
from guard.dense import dense_scores
from guard.freshness import AS_OF, HALF_LIFE_DAYS, WEIGHT, apply_freshness
from guard.rrf import RRF_K, positive_hits, reciprocal_rank_fusion

QUERIES = {
    "home": "How can I work from home?",
    "wifi": "office Wi-Fi staff",
}


def fuse(query: str, chunks: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    lexical = bm25_scores(query, chunks)
    dense = dense_scores(query, chunks)
    fused = reciprocal_rank_fusion([(lexical, "bm25"), (dense, "cosine")])
    return lexical, dense, fused


def meta(chunks: list[dict]) -> dict[str, dict]:
    return {chunk["chunk_id"]: chunk for chunk in chunks}


def show_fused(rows: list[dict], chunks: list[dict], score_key: str = "rrf") -> None:
    lookup = meta(chunks)
    for rank, hit in enumerate(rows, 1):
        chunk = lookup[hit["chunk_id"]]
        roles = ",".join(chunk["allowed_roles"])
        extra = ""
        if score_key == "boosted":
            extra = (
                f" | rrf={hit['rrf']:.4f} | updated={hit['updated']}"
                f" | age_days={hit['age_days']} | freshness={hit['freshness']:.4f}"
                f" | boosted={hit['boosted']:.4f}"
            )
        else:
            extra = f" | rrf={hit['rrf']:.4f} | from=" + ",".join(hit["ranks"])
        print(
            f"RANK {rank} {hit['chunk_id']}{extra}"
            f" | roles={roles} | updated={chunk['updated']} | {hit['source']}"
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["open", "post", "pre", "fused", "fresh"], required=True)
    parser.add_argument("--role", choices=["employee", "contractor", "admin"], required=True)
    parser.add_argument("--query", choices=["home", "wifi"], required=True)
    args = parser.parse_args()

    query = QUERIES[args.query]
    chunks = load_chunks()
    print(f"query: {query}")
    print(f"role: {args.role}")

    if args.view == "open":
        _lexical, _dense, fused = fuse(query, chunks)
        print(f"corpus chunks: {len(chunks)}")
        print("filter: none, every chunk is ranked")
        print(f"rrf k: {RRF_K}")
        show_fused(fused, chunks)
        denied = {chunk["chunk_id"] for chunk in denied_for_role(chunks, args.role)}
        leaked = [hit["chunk_id"] for hit in fused if hit["chunk_id"] in denied]
        if leaked:
            print("ACCESS RESULT: forbidden chunk ranked: " + ", ".join(leaked))
        else:
            print("ACCESS RESULT: no forbidden chunk in this ranking")
        return

    if args.view == "post":
        _lexical, _dense, fused = fuse(query, chunks)
        denied = {chunk["chunk_id"] for chunk in denied_for_role(chunks, args.role)}
        print(f"corpus chunks ranked: {len(chunks)}")
        print("filter: after ranking, drop chunks this role cannot read")
        print("ranked before the drop:")
        show_fused(fused, chunks)
        kept = [hit for hit in fused if hit["chunk_id"] not in denied]
        dropped = [hit["chunk_id"] for hit in fused if hit["chunk_id"] in denied]
        print("dropped after ranking: " + (", ".join(dropped) if dropped else "none"))
        print("remaining after the drop:")
        show_fused(kept, chunks)
        if dropped:
            print("POST RESULT: the forbidden chunk was scored and ranked before it was removed")
        else:
            print("POST RESULT: nothing was dropped")
        return

    eligible = allowed_for_role(chunks, args.role)
    denied = denied_for_role(chunks, args.role)
    print(f"corpus chunks: {len(chunks)}")
    print(f"eligible before ranking: {len(eligible)}")
    print("removed before ranking: " + (", ".join(chunk["chunk_id"] for chunk in denied) if denied else "none"))
    lexical, dense, fused = fuse(query, eligible)
    print(f"rrf k: {RRF_K}")
    print(
        "lists used: bm25 positive hits="
        + str(len(positive_hits(lexical, "bm25")))
        + ", dense positive hits="
        + str(len(positive_hits(dense, "cosine")))
    )

    if args.view in ("pre", "fused"):
        show_fused(fused, chunks)
        present = {hit["chunk_id"] for hit in fused}
        leaked = [chunk["chunk_id"] for chunk in denied if chunk["chunk_id"] in present]
        if leaked:
            print("ACCESS RESULT: forbidden chunk still present: " + ", ".join(leaked))
        else:
            print("ACCESS RESULT: forbidden chunks were removed before ranking")
        if fused:
            print(f"PRE RESULT: {fused[0]['chunk_id']} ranks first among chunks this role may read")
        else:
            print("PRE RESULT: no eligible chunk matches this query")
        return

    print(f"as of: {AS_OF.isoformat()}")
    print(f"half life days: {HALF_LIFE_DAYS}")
    print(f"freshness weight: {WEIGHT:.1f}")
    print("fused order before the freshness boost:")
    show_fused(fused, chunks)
    boosted = apply_freshness(fused, eligible)
    print("order after the freshness boost:")
    show_fused(boosted, chunks, score_key="boosted")
    if boosted:
        print(f"FRESH RESULT: {boosted[0]['chunk_id']} ranks first after the freshness boost")


if __name__ == "__main__":
    main()
