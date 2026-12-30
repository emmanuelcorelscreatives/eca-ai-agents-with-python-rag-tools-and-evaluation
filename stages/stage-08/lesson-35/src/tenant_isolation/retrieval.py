"""Naive shared-index retrieval, post-hoc filtering, and tenant scope before ranking."""

from tenant_isolation.index import load_index, score


def rank(query: str, records: list[dict]) -> list[dict]:
    scored = [(score(query, record), record["id"], record) for record in records]
    scored.sort(key=lambda row: (-row[0], row[1]))
    return [record for points, _id, record in scored if points > 0]


def naive_retrieve(query: str, top_k: int = 1) -> list[dict]:
    return rank(query, load_index())[:top_k]


def posthoc_retrieve(query: str, tenant: str, top_k: int = 1) -> list[dict]:
    ranked = rank(query, load_index())[:top_k]
    return [record for record in ranked if record["tenant"] == tenant]


def scoped_retrieve(query: str, tenant: str, top_k: int = 1) -> list[dict]:
    scoped = [record for record in load_index() if record["tenant"] == tenant]
    return rank(query, scoped)[:top_k]
