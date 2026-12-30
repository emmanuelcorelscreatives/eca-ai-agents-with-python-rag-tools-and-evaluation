"""Build the golden dataset retrieval metric report."""

from __future__ import annotations

import json
from pathlib import Path

from retrieval_metrics.metrics import mean_scores, score_case
from retrieval_metrics.retrievers import rank

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = json.loads((ROOT / "data" / "golden.json").read_text())["cases"]
K = 3


def evaluate(mode: str, k: int = K) -> dict:
    rows = []
    for case in GOLDEN:
        ranked = rank(mode, case["query"])
        metrics = score_case(ranked, case["relevant"], k)
        rows.append({
            "id": case["id"],
            "query": case["query"],
            "relevant": case["relevant"],
            "ranked": ranked[:k],
            **metrics,
        })
    return {"mode": mode, "k": k, "cases": rows, "mean": mean_scores(rows)}
