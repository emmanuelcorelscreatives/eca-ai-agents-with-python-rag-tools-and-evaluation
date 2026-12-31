"""Score recorded prompt answers against the expected refund answers."""

from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data" / "eval_cases.json"


def load_cases() -> dict:
    return json.loads(DATA.read_text())


def normalize(text: str) -> str:
    return " ".join(text.lower().split())


def score_variant(variant: dict, cases: list[dict]) -> dict:
    rows = []
    passed = 0
    for case in cases:
        answer = variant["answers"][case["id"]]
        ok = normalize(answer) == normalize(case["expected"])
        passed += int(ok)
        rows.append({
            "id": case["id"],
            "expected": case["expected"],
            "answer": answer,
            "pass": ok,
        })
    total = len(cases)
    return {
        "name": variant["name"],
        "passed": passed,
        "total": total,
        "score": round(passed / total, 2),
        "rows": rows,
    }
