"""Rewrite a mismatched query, expand it into several queries, and diagnose a retrieval miss."""

import argparse

from rewrite.access import denied_for_role
from rewrite.cross_encoder import rerank
from rewrite.diagnose import diagnose
from rewrite.freshness import AS_OF
from rewrite.rewrite import EXPECTED, ORIGINAL, multi_query, retrieve, rewrite_query

CANDIDATE_K = 5


def show_rows(rows: list[dict], chunks: list[dict], label: str) -> None:
    lookup = {chunk["chunk_id"]: chunk for chunk in chunks}
    for rank, hit in enumerate(rows, 1):
        chunk = lookup[hit["chunk_id"]]
        score = hit.get("boosted", hit.get("rrf", 0.0))
        key = "boosted" if "boosted" in hit else "rrf"
        ranks = ""
        if hit.get("ranks"):
            ranks = " | from=" + ",".join(hit["ranks"])
        print(
            f"{label} {rank} {hit['chunk_id']}"
            f" | {key}={score:.4f}"
            f"{ranks}"
            f" | {chunk['text']}"
        )


def header(query: str, role: str, chunks: list[dict], eligible: list[dict], top: int) -> None:
    denied = denied_for_role(chunks, role)
    print(f"query: {query}")
    print(f"role: {role}")
    print(f"corpus chunks: {len(chunks)}")
    print(f"eligible before ranking: {len(eligible)}")
    print("removed before ranking: " + (", ".join(c["chunk_id"] for c in denied) if denied else "none"))
    print(f"as of: {AS_OF.isoformat()}")
    print(f"candidate cutoff: top {top} after fusion and the freshness boost")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["original", "rerank", "rewrite", "multi", "diagnose"], required=True)
    parser.add_argument("--role", choices=["employee", "contractor", "admin"], default="contractor")
    parser.add_argument("--top", type=int, default=CANDIDATE_K)
    args = parser.parse_args()

    if args.view == "rewrite":
        rewritten, applied = rewrite_query(ORIGINAL)
        print(f"original query: {ORIGINAL}")
        print("replacements: " + ("; ".join(applied) if applied else "none"))
        print(f"rewritten query: {rewritten}")
        chunks, eligible, boosted = retrieve(rewritten, args.role)
        header(rewritten, args.role, chunks, eligible, args.top)
        shortlist = boosted[: args.top]
        show_rows(shortlist, chunks, "REWRITE")
        ids = [hit["chunk_id"] for hit in boosted]
        if EXPECTED in ids:
            print(f"REWRITE RESULT: {EXPECTED} is rank {ids.index(EXPECTED) + 1} for the rewritten query")
        else:
            print(f"REWRITE RESULT: {EXPECTED} is still absent")
        return

    if args.view == "multi":
        chunks, eligible, _boosted = retrieve(ORIGINAL, args.role)
        header(ORIGINAL, args.role, chunks, eligible, args.top)
        runs, fused = multi_query(args.role)
        for name, query, rows in runs:
            print(f"{name}: {query}")
            ids = [hit["chunk_id"] for hit in rows]
            if EXPECTED in ids:
                print(f"  {EXPECTED} rank {ids.index(EXPECTED) + 1}")
            else:
                print(f"  {EXPECTED} absent")
            if rows:
                print(f"  first: {rows[0]['chunk_id']}")
        print("multi-query fusion:")
        show_rows(fused[: args.top], chunks, "MULTI")
        ids = [hit["chunk_id"] for hit in fused]
        if ids and ids[0] == EXPECTED:
            print(f"MULTI RESULT: {EXPECTED} ranks first after multi-query fusion")
        elif EXPECTED in ids:
            print(f"MULTI RESULT: {EXPECTED} is rank {ids.index(EXPECTED) + 1} after multi-query fusion")
        else:
            print(f"MULTI RESULT: {EXPECTED} is absent after multi-query fusion")
        return

    if args.view == "diagnose":
        report = diagnose(args.role, top=args.top)
        print(f"original query: {report['query']}")
        print(f"role: {report['role']}")
        print(f"expected chunk: {report['expected']}")
        print("CHECK 1 corpus: " + ("laptop-loaner is in the corpus" if report["in_corpus"] else "laptop-loaner is not in the corpus"))
        if report["eligible"]:
            print("CHECK 2 access: laptop-loaner is eligible for this role")
        else:
            print("CHECK 2 access: the role filter removed laptop-loaner")
        print("removed before ranking: " + (", ".join(report["denied"]) if report["denied"] else "none"))
        shared = ",".join(report["shared"]) if report["shared"] else "none"
        print(f"CHECK 3 vocabulary: original query shares content terms with laptop-loaner: {shared}")
        if report["retrieved"]:
            print(f"CHECK 4 retrieved: laptop-loaner is rank {report['rank']} in the original result list")
        else:
            print("CHECK 4 retrieved: laptop-loaner is absent from the original result list")
        if not report["retrieved"]:
            print("CHECK 5 cutoff: not the cause, because the chunk was not retrieved")
        elif not report["in_shortlist"]:
            print(f"CHECK 5 cutoff: top {report['top']} dropped laptop-loaner")
        else:
            print(f"CHECK 5 cutoff: laptop-loaner is inside the top {report['top']}")
        look_shared = ",".join(report["lookalike_shared"]) if report["lookalike_shared"] else "none"
        print(f"CHECK 6 lookalike: {report['lookalike']} is first and shares {look_shared}")
        print(f"rewritten query: {report['rewritten']}")
        if report["rewrite_rank"] is None:
            print("CHECK 7 rewrite: laptop-loaner is still absent after rewriting")
        else:
            print(f"CHECK 7 rewrite: rewritten query retrieves laptop-loaner at rank {report['rewrite_rank']}")
        print(f"DIAGNOSIS RESULT: {report['cause']}")
        return

    chunks, eligible, boosted = retrieve(ORIGINAL, args.role)
    header(ORIGINAL, args.role, chunks, eligible, args.top)
    shortlist = boosted[: args.top]
    if args.view == "original":
        show_rows(shortlist, chunks, "ORIGINAL")
        ids = [hit["chunk_id"] for hit in boosted]
        if EXPECTED in ids:
            print(f"ORIGINAL RESULT: {EXPECTED} is rank {ids.index(EXPECTED) + 1}")
        else:
            print(f"ORIGINAL RESULT: {EXPECTED} is absent from the original result list")
        if shortlist:
            print(f"ORIGINAL RESULT: {shortlist[0]['chunk_id']} is first for the original query")
        return

    print("candidate order before reranking:")
    show_rows(shortlist, chunks, "CANDIDATE")
    reranked = rerank(ORIGINAL, shortlist, chunks)
    print("order after cross-encoder reranking:")
    for rank, hit in enumerate(reranked, 1):
        print(
            f"RERANK {rank} {hit['chunk_id']}"
            f" | pair_score={hit['pair_score']:.1f}"
            f" | was_candidate={hit['candidate_rank']}"
            f" | {hit['text']}"
        )
    ids = [hit["chunk_id"] for hit in reranked]
    if EXPECTED in ids:
        print(f"RERANK RESULT: {EXPECTED} is rank {ids.index(EXPECTED) + 1} after reranking")
    else:
        print(f"RERANK RESULT: {EXPECTED} is still absent, because reranking only reorders the shortlist")


if __name__ == "__main__":
    main()
