"""Compare prompt A and prompt B, and block the candidate when it regresses."""

from __future__ import annotations

from gate_lab.score import load_cases, score_variant


def compare() -> dict:
    data = load_cases()
    baseline = score_variant(data["baseline"], data["cases"])
    candidate = score_variant(data["candidate"], data["cases"])
    regressions = []
    for base_row, cand_row in zip(baseline["rows"], candidate["rows"]):
        if base_row["pass"] and not cand_row["pass"]:
            regressions.append(cand_row["id"])
    blocked = candidate["score"] < baseline["score"]
    return {
        "baseline": baseline,
        "candidate": candidate,
        "regressions": regressions,
        "blocked": blocked,
        "exit_code": 1 if blocked else 0,
    }
