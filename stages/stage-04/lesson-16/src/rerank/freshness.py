"""Freshness boost applied after reciprocal rank fusion.

freshness = 0.5 ** (age_days / HALF_LIFE_DAYS)
boosted = rrf * (1 + WEIGHT * freshness)

The as-of date is fixed in the lab so the same corpus always produces the
same ages. HALF_LIFE_DAYS is 180: a chunk loses half of its freshness
weight every 180 days. WEIGHT is 1.0, so a brand-new chunk can at most
double its fusion score, and an old chunk keeps almost all of its fusion
score. Access control is not part of this boost. A forbidden chunk is
already gone before ranking.
"""

from datetime import date

AS_OF = date(2027, 1, 15)
HALF_LIFE_DAYS = 180
WEIGHT = 1.0


def age_days(updated: str, as_of: date = AS_OF) -> int:
    year, month, day = (int(part) for part in updated.split("-"))
    return (as_of - date(year, month, day)).days


def freshness(updated: str, as_of: date = AS_OF, half_life: int = HALF_LIFE_DAYS) -> float:
    age = age_days(updated, as_of)
    if age < 0:
        age = 0
    return 0.5 ** (age / half_life)


def apply_freshness(fused: list[dict], chunks: list[dict], weight: float = WEIGHT) -> list[dict]:
    by_id = {chunk["chunk_id"]: chunk for chunk in chunks}
    boosted = []
    for hit in fused:
        chunk = by_id[hit["chunk_id"]]
        fresh = freshness(chunk["updated"])
        row = dict(hit)
        row["updated"] = chunk["updated"]
        row["age_days"] = age_days(chunk["updated"])
        row["freshness"] = fresh
        row["boosted"] = hit["rrf"] * (1.0 + weight * fresh)
        boosted.append(row)
    boosted.sort(key=lambda item: (-item["boosted"], item["chunk_id"]))
    return boosted
