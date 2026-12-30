"""Real Okapi BM25 lexical ranking over the lesson chunks."""

import json
import math
import re
from collections import Counter
from pathlib import Path

CHUNKS = Path("chunks/chunks.json")

# Lucene and Elasticsearch defaults.
K1 = 1.5
B = 0.75


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower().replace("wi-fi", "wifi"))


def load_chunks(path: Path = CHUNKS) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def idf(doc_freq: int, doc_count: int) -> float:
    # Lucene form: always positive, even when a term appears in every chunk.
    return math.log(1.0 + (doc_count - doc_freq + 0.5) / (doc_freq + 0.5))


def bm25_scores(query: str, chunks: list[dict] | None = None) -> list[dict]:
    chunks = load_chunks() if chunks is None else chunks
    docs = [(chunk, tokenize(chunk["text"])) for chunk in chunks]
    doc_count = len(docs)
    avgdl = sum(len(tokens) for _chunk, tokens in docs) / doc_count
    query_terms = tokenize(query)
    df = Counter()
    for _chunk, tokens in docs:
        df.update(set(tokens))

    scored = []
    for chunk, tokens in docs:
        tf = Counter(tokens)
        length = len(tokens)
        score = 0.0
        matched = []
        for term in query_terms:
            freq = tf.get(term, 0)
            if freq == 0:
                continue
            matched.append(term)
            denom = freq + K1 * (1.0 - B + B * length / avgdl)
            score += idf(df[term], doc_count) * (freq * (K1 + 1.0)) / denom
        scored.append({
            "chunk_id": chunk["chunk_id"],
            "source": chunk["source"],
            "text": chunk["text"],
            "bm25": score,
            "matched": matched,
        })
    scored.sort(key=lambda item: (-item["bm25"], item["chunk_id"]))
    return scored
