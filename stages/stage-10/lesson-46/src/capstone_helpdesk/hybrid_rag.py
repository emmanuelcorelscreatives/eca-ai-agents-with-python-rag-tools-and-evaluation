"""Hybrid retrieval combining BM25 lexical search and semantic vector cosine via RRF."""
from dataclasses import dataclass
import math
import re
from capstone_helpdesk.kb import KB_DOCS, KBDoc

CONCEPTS: list[tuple[str, set[str]]] = [
    ("refund", {"refund", "return", "money", "back", "reimburse", "30"}),
    ("damage", {"damaged", "broken", "cracked", "shattered", "replacement", "laptop"}),
    ("shipping", {"package", "tracking", "delivered", "missing", "carrier", "trace"}),
    ("billing", {"billing", "duplicate", "double", "charged", "invoice", "escalation"}),
    ("warranty", {"warranty", "defect", "manufacturing", "12-month", "hardware"}),
]


@dataclass(frozen=True)
class SearchHit:
    doc_id: str
    title: str
    rrf_score: float
    bm25_rank: int
    vec_rank: int
    snippet: str


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9-]+", text.lower())


def bm25_scores(query: str, docs: list[KBDoc] = KB_DOCS) -> dict[str, float]:
    q_terms = tokenize(query)
    doc_tokens = {d.doc_id: tokenize(f"{d.doc_id} {d.title} {d.text}") for d in docs}
    avg_len = sum(len(t) for t in doc_tokens.values()) / max(1, len(docs))
    n_docs = len(docs)
    scores: dict[str, float] = {}
    for d in docs:
        toks = doc_tokens[d.doc_id]
        dl = len(toks)
        total = 0.0
        for term in set(q_terms):
            tf = toks.count(term)
            if tf == 0:
                continue
            df = sum(1 for dt in doc_tokens.values() if term in dt)
            idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
            total += idf * (tf * 2.5) / (tf + 1.5 * (0.25 + 0.75 * dl / avg_len))
        scores[d.doc_id] = round(total, 6)
    return scores


def embed(text: str) -> list[float]:
    toks = set(tokenize(text))
    vec = [float(len(toks & words)) for _, words in CONCEPTS]
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def vector_scores(query: str, docs: list[KBDoc] = KB_DOCS) -> dict[str, float]:
    qv = embed(query)
    out: dict[str, float] = {}
    for d in docs:
        dv = embed(f"{d.title} {d.text}")
        out[d.doc_id] = round(sum(a * b for a, b in zip(qv, dv)), 6)
    return out


def hybrid_search(query: str, top_k: int = 2, rrf_k: int = 60) -> list[SearchHit]:
    b_map = bm25_scores(query)
    v_map = vector_scores(query)
    b_order = sorted(b_map, key=lambda k: (-b_map[k], k))
    v_order = sorted(v_map, key=lambda k: (-v_map[k], k))
    b_rank = {doc_id: i + 1 for i, doc_id in enumerate(b_order)}
    v_rank = {doc_id: i + 1 for i, doc_id in enumerate(v_order)}
    docs_by_id = {d.doc_id: d for d in KB_DOCS}
    hits: list[SearchHit] = []
    for doc_id, doc in docs_by_id.items():
        rrf = 1.0 / (rrf_k + b_rank[doc_id]) + 1.0 / (rrf_k + v_rank[doc_id])
        hits.append(SearchHit(doc_id, doc.title, round(rrf, 6), b_rank[doc_id], v_rank[doc_id], doc.text))
    hits.sort(key=lambda h: (-h.rrf_score, h.doc_id))
    return hits[:top_k]
