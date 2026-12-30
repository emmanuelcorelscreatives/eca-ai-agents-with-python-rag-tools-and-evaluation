"""Two deterministic offline retrievers over the lesson corpus.

The naive retriever ignores the query and returns documents in a fixed
popularity order. The lexical retriever scores each document by how many
query words appear in its text, then breaks ties by document id.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = json.loads((ROOT / "data" / "corpus.json").read_text())["documents"]

# Fixed order used by the naive retriever. It prefers billing and VPN pages.
NAIVE_ORDER = [
    "invoice-copy",
    "vpn-access",
    "refund-policy",
    "shipping-delay",
    "account-lock",
    "reset-password",
]


def tokenize(text: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if len(token) > 2}


def naive_rank(query: str) -> list[str]:
    del query
    return list(NAIVE_ORDER)


def lexical_rank(query: str) -> list[str]:
    query_terms = tokenize(query)
    scored = []
    for doc in CORPUS:
        overlap = len(query_terms & tokenize(doc["text"] + " " + doc["id"].replace("-", " ")))
        scored.append((-overlap, doc["id"]))
    scored.sort()
    return [doc_id for _, doc_id in scored]


def rank(mode: str, query: str) -> list[str]:
    if mode == "naive":
        return naive_rank(query)
    if mode == "lexical":
        return lexical_rank(query)
    raise ValueError(f"unknown mode: {mode}")
