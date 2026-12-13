AI Agents with Python: RAG, Tools and Evaluation — Lesson 28: Store Vectors and Metadata
Resource: index_demo.py
Purpose: One-time local Chroma build and separate-process inspection that checks stored metadata and traces a vector hit to source records.

import json
import math
import sys

import chromadb

INPUT = "index_input.json"
INDEX_PATH = "demo_index"
COLLECTION = "helpdesk_chunks"


def load_input():
    with open(INPUT, encoding="utf-8") as source:
        return json.load(source)


def metadata_for(chunk, doc):
    return {
        "doc_id": doc["doc_id"],
        "version": doc["version"],
        "source_location": doc["source_path"] + "#" + chunk["anchor"],
        "classification": doc["classification"],
        "access_scope": doc["access_scope"],
    }


def prepare(data):
    docs = {doc["doc_id"]: doc for doc in data["documents"]}
    if len(docs) != len(data["documents"]):
        raise ValueError("Repeated document ID")
    chunks = {chunk["chunk_id"]: chunk for chunk in data["chunks"]}
    if len(chunks) != len(data["chunks"]) or not chunks:
        raise ValueError("Repeated chunk ID or no chunks")
    expected = {}
    for chunk_id, chunk in chunks.items():
        doc = docs.get(chunk["doc_id"])
        if doc is None:
            raise ValueError(f"Missing document for {chunk_id}")
        vector = chunk["embedding"]
        if (len(vector) != data["dimensions"] or
            any(isinstance(x, bool) or not isinstance(x, (int, float))
                or not math.isfinite(x) for x in vector)):
            raise ValueError(f"Invalid vector for {chunk_id}")
        expected[chunk_id] = metadata_for(chunk, doc)
    return docs, chunks, expected


def build(data, chunks, expected):
    client = chromadb.PersistentClient(path=INDEX_PATH)
    collection = client.create_collection(
        name=COLLECTION,
        metadata={"embedding_model": data["embedding_model"],
                  "dimensions": data["dimensions"]},
    )
    ids = list(chunks)
    collection.add(
        ids=ids,
        embeddings=[chunks[chunk_id]["embedding"] for chunk_id in ids],
        metadatas=[expected[chunk_id] for chunk_id in ids],
    )
    print(f"stored_count={collection.count()}")


def inspect(data, docs, chunks, expected):
    client = chromadb.PersistentClient(path=INDEX_PATH)
    collection = client.get_collection(name=COLLECTION)
    if collection.metadata != {
        "embedding_model": data["embedding_model"],
        "dimensions": data["dimensions"],
    }:
        raise RuntimeError("Vector-set metadata differs")
    ids = list(chunks)
    if collection.count() != len(ids):
        raise RuntimeError("Stored count differs")
    found = collection.get(ids=ids, include=["metadatas"])
    returned = dict(zip(found["ids"], found["metadatas"]))
    if len(found["ids"]) != len(ids) or returned != expected:
        raise RuntimeError("Stored chunk metadata differs")
    first_id = ids[0]
    result = collection.query(
        query_embeddings=[chunks[first_id]["embedding"]],
        n_results=1,
        include=["metadatas"],
    )
    hit_id = result["ids"][0][0]
    hit_metadata = result["metadatas"][0][0]
    if hit_id != first_id or hit_metadata != expected[hit_id]:
        raise RuntimeError("Probe hit differs from its source record")
    chunk = chunks[hit_id]
    doc = docs[chunk["doc_id"]]
    print(f"stored_count={collection.count()}")
    print(f"chunk_id={hit_id}")
    print(f"doc_id={doc['doc_id']} version={doc['version']}")
    print(f"source_location={hit_metadata['source_location']}")
    print(f"access_scope={hit_metadata['access_scope']}")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in {"build", "inspect"}:
        raise SystemExit("Usage: python index_demo.py build|inspect")
    data = load_input()
    docs, chunks, expected = prepare(data)
    if sys.argv[1] == "build":
        build(data, chunks, expected)
    else:
        inspect(data, docs, chunks, expected)


if __name__ == "__main__":
    main()


Verified course plan date: 2026-10-23