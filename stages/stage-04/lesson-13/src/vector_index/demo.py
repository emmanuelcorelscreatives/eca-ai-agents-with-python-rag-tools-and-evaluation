"""Show embeddings, the SQLite index, or cosine search results."""

import argparse
import json

from vector_index.embed import concept_names, cosine, embed
from vector_index.index import DB, build_index, load_chunks, search

QUERY = "How can I work from home?"


def show_vector(vector: list[float]) -> str:
    return "[" + ", ".join(f"{value:.3f}" for value in vector) + "]"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["embed", "index", "search"], default="search")
    args = parser.parse_args()
    if args.view == "embed":
        print("concepts: " + ", ".join(concept_names()))
        query_vector = embed(QUERY)
        print(f"query: {QUERY}")
        print(f"query vector: {show_vector(query_vector)}")
        for chunk in load_chunks():
            vector = embed(chunk["text"])
            score = cosine(query_vector, vector)
            print(f"EMBED {chunk['chunk_id']} | cosine={score:.3f} | {show_vector(vector)}")
        return
    count = build_index()
    if args.view == "index":
        print(f"index: {DB}")
        print(f"vectors stored: {count}")
        print("dimensions: " + str(len(concept_names())))
        print("INDEX RESULT: each chunk is stored once, sorted by chunk id, with its embedding")
        return
    print(f"query: {QUERY}")
    for rank, hit in enumerate(search(QUERY), 1):
        print(f"RANK {rank} {hit['chunk_id']} | cosine={hit['cosine']:.3f} | {hit['source']}")
    top = search(QUERY, limit=1)[0]
    print(f"SEARCH RESULT: {top['chunk_id']} is the nearest vector for a work-from-home question")


if __name__ == "__main__":
    main()
