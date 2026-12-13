AI Agents with Python: RAG, Tools and Evaluation — Lesson 31: Implement Semantic Retrieval
Resource: scripts/inspect_retrieval.py
Purpose: Run a local, synthetic-corpus-only Chroma search and inspect candidates with their stored provenance.

import argparse
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect local vector-search candidates")
    parser.add_argument("--index-dir", type=Path, required=True)
    parser.add_argument("--collection", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--question", required=True)
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--normalize", action="store_true")
    args = parser.parse_args()

    if not args.question.strip():
        parser.error("--question must not be blank")
    if not 1 <= args.k <= 20:
        parser.error("--k must be between 1 and 20")
    if not args.index_dir.is_dir():
        parser.error("--index-dir must be an existing directory")

    client = chromadb.PersistentClient(path=str(args.index_dir))
    collection = client.get_collection(name=args.collection)
    count = collection.count()
    if count == 0:
        parser.error("the selected collection has no chunks")

    # Match the recorded model and encoding settings from indexing.
    model = SentenceTransformer(args.model)
    query_vector = model.encode(
        [args.question], normalize_embeddings=args.normalize
    ).tolist()

    results = collection.query(
        query_embeddings=query_vector,
        n_results=min(args.k, count),
        include=["documents", "metadatas", "distances"],
    )

    ids = results["ids"][0]
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]
    print(f"question={args.question!r} candidates={len(ids)}")
    for rank, (chunk_id, document, metadata, distance) in enumerate(
        zip(ids, documents, metadatas, distances), start=1
    ):
        preview = " ".join((document or "").split())[:240]
        print(f"rank={rank} chunk_id={chunk_id} distance={distance}")
        print(f"  source={metadata or {}}")
        print(f"  preview={preview}")


if __name__ == "__main__":
    main()


Verified course plan date: 2026-10-23