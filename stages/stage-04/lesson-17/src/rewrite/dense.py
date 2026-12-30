"""Lesson 13 concept embedding, reused here as the dense side of hybrid search.

This is a hand-written concept list, not a learned embedding model.
A production system would replace embed() with a model such as a
sentence-transformers encoder, or an embedding API, and keep the same
cosine ranking step.
"""

import math
import re

CONCEPTS = (
    ("vpn", ("vpn", "remote", "home", "gateway")),
    ("split", ("split", "tunneling")),
    ("mfa", ("mfa", "multi", "factor", "authentication")),
    ("wifi", ("wifi", "wireless", "staff")),
    ("guest", ("guest", "visitor", "visitors")),
    ("printer", ("printer", "print", "queue", "spooler")),
)


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower().replace("wi-fi", "wifi"))


def embed(text: str) -> list[float]:
    words = tokens(text)
    vector = []
    for _name, synonyms in CONCEPTS:
        vector.append(float(sum(words.count(word) for word in synonyms)))
    return l2_normalize(vector)


def l2_normalize(vector: list[float]) -> list[float]:
    length = math.sqrt(sum(value * value for value in vector))
    if length == 0:
        return vector
    return [value / length for value in vector]


def cosine(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("vectors must have the same number of dimensions")
    return sum(a * b for a, b in zip(left, right))


def dense_scores(query: str, chunks: list[dict]) -> list[dict]:
    query_vector = embed(query)
    scored = []
    for chunk in chunks:
        scored.append({
            "chunk_id": chunk["chunk_id"],
            "source": chunk["source"],
            "text": chunk["text"],
            "cosine": cosine(query_vector, embed(chunk["text"])),
        })
    scored.sort(key=lambda item: (-item["cosine"], item["chunk_id"]))
    return scored
