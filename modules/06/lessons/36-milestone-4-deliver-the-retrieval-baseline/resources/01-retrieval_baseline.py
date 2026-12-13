AI Agents with Python: RAG, Tools and Evaluation — Lesson 36: Milestone 4: Deliver the Retrieval Baseline
Resource: retrieval_baseline.py
Purpose: A local retrieval interface for an existing synthetic Chroma index; returns authorized semantic or hybrid evidence with versioned IDs and diagnostics.

import argparse
import json

import chromadb

# Local synthetic test identities only; production scopes come from server-side auth.
TEST_SCOPES = {"staff": ("all",), "it": ("all", "it")}
CORPUS_VERSION = "v3"


def checked_rows(result, allowed):
    ids = result["ids"][0]
    texts = result["documents"][0]
    metas = result["metadatas"][0]
    distances = result["distances"][0]
    if not (len(ids) == len(texts) == len(metas) == len(distances)):
        raise ValueError("Invalid index record")
    rows = []
    for chunk_id, text, meta, distance in zip(ids, texts, metas, distances):
        if not isinstance(meta, dict):
            raise ValueError("Invalid index record")
        required = ("chunk_id", "doc_id", "doc_version", "section",
                    "location", "scope", "active", "corpus_version")
        if any(key not in meta for key in required):
            raise ValueError("Invalid index record")
        if (not isinstance(chunk_id, str) or not isinstance(text, str)
                or not text.strip() or not all(isinstance(meta[k], str)
                and meta[k] for k in required if k != "active")
                or meta["active"] is not True
                or meta["scope"] not in allowed
                or meta["corpus_version"] != CORPUS_VERSION
                or meta["chunk_id"] != chunk_id
                or not chunk_id.startswith(
                    f'{meta["doc_id"]}:{meta["doc_version"]}:')):
            raise ValueError("Invalid index record")
        rows.append({
            "chunk_id": chunk_id, "doc_id": meta["doc_id"],
            "doc_version": meta["doc_version"],
            "section": meta["section"], "location": meta["location"],
            "scope": meta["scope"], "text": text,
            "semantic_distance": distance,
        })
    return rows


def retrieve(collection, question, mode, term, allowed, limit=3):
    if not question.strip() or not 1 <= limit <= 10:
        raise ValueError("Invalid request")
    if mode == "hybrid" and not term.strip():
        raise ValueError("Hybrid mode requires an exact term")
    where = {"$and": [
        {"scope": {"$in": list(allowed)}},
        {"active": True},
        {"corpus_version": CORPUS_VERSION},
    ]}
    options = dict(query_texts=[question], where=where,
                   n_results=limit * 3,
                   include=["documents", "metadatas", "distances"])
    semantic = checked_rows(collection.query(**options), allowed)
    term_rows = []
    if mode == "hybrid":
        term_rows = checked_rows(collection.query(
            **options, where_document={"$contains": term}), allowed)

    by_id = {}
    for branch, rows in (("semantic", semantic), ("term", term_rows)):
        for rank, row in enumerate(rows, 1):
            item = by_id.setdefault(row["chunk_id"],
                                    {**row, "branches": [], "branch_ranks": {},
                                     "fusion_rank_value": 0.0})
            item["branches"].append(branch)
            item["branch_ranks"][branch] = rank
            item["fusion_rank_value"] += 1 / (60 + rank)
    evidence = sorted(by_id.values(),
                      key=lambda row: (-row["fusion_rank_value"], row["chunk_id"]))[:limit]

    # This is the only passage list eligible to become model context later.
    context_candidate = [row["text"] for row in evidence]
    if any(row["scope"] not in allowed for row in evidence):
        raise ValueError("Invalid index record")
    # Synthetic regression marker: place it only in a restricted fixture record.
    if allowed == TEST_SCOPES["staff"] and any(
            "PRIVATE_ONLY_CANARY" in text for text in context_candidate):
        raise ValueError("Invalid index record")

    return {"status": "ok", "evidence": evidence,
            "diagnostics": {"mode": mode, "corpus_version": CORPUS_VERSION,
                            "requested_limit": limit,
                            "semantic_candidates": len(semantic),
                            "term_candidates": len(term_rows),
                            "selected_count": len(evidence)}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=TEST_SCOPES, required=True)
    parser.add_argument("--mode", choices=("semantic", "hybrid"), required=True)
    parser.add_argument("--question", required=True)
    parser.add_argument("--term", default="")
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()
    try:
        client = chromadb.PersistentClient(path="data/chroma")
        # Use the embedding configuration compatible with the existing index.
        collection = client.get_collection("helpdesk_chunks")
        bundle = retrieve(collection, args.question, args.mode, args.term,
                          TEST_SCOPES[args.case], args.limit)
    except Exception:
        # Do not print raw provider errors or retrieved documents on failure.
        bundle = {"status": "retrieval_error", "evidence": [],
                  "diagnostics": {}}
    print(json.dumps(bundle, indent=2))


if __name__ == "__main__":
    main()

# Expected existing index: data/chroma, collection helpdesk_chunks.
# Each indexed record needs document text and metadata fields chunk_id,
# doc_id, doc_version, section, location, scope, active, corpus_version.
# Example ID shape: vpn-policy:v2:c03; scope is all or it; active is True;
# corpus_version is v3. Supply those fields from the trusted corpus manifest.
# For the restricted fixture, put PRIVATE_ONLY_CANARY only in an it-scope
# document. Do not treat the --case option as authentication outside this
# local synthetic exercise.


Verified course plan date: 2026-10-23