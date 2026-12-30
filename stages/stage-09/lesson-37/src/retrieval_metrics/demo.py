"""Print lesson cases for the golden dataset and retrieval metrics."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from retrieval_metrics.report import evaluate


def show_ranking(mode: str, case_id: str) -> None:
    report = evaluate(mode)
    row = next(item for item in report["cases"] if item["id"] == case_id)
    label = f"{case_id} {mode}".upper().replace("-", " ")
    print(f"{label} QUERY: {row['query']}")
    print(f"{label} RELEVANT: {', '.join(row['relevant'])}")
    print(f"{label} TOP 3: {', '.join(row['ranked'])}")
    print(f"{label} RECALL@3: {row['recall_at_k']:.4f}")
    print(f"{label} MRR: {row['mrr']:.4f}")
    print(f"{label} CONTEXT PRECISION: {row['context_precision']:.4f}")
    print(f"{label} CONTEXT RECALL: {row['context_recall']:.4f}")


def show_report(mode: str) -> None:
    report = evaluate(mode)
    print(f"REPORT MODE: {mode}")
    print(f"REPORT K: {report['k']}")
    for row in report["cases"]:
        print(
            f"CASE {row['id']}: top3={','.join(row['ranked'])} "
            f"recall@3={row['recall_at_k']:.4f} mrr={row['mrr']:.4f} "
            f"context_precision={row['context_precision']:.4f} "
            f"context_recall={row['context_recall']:.4f}"
        )
    mean = report["mean"]
    print(
        f"MEAN recall@3={mean['recall_at_k']:.4f} mrr={mean['mrr']:.4f} "
        f"context_precision={mean['context_precision']:.4f} "
        f"context_recall={mean['context_recall']:.4f}"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True)
    args = parser.parse_args()
    if args.case == "golden":
        root = Path(__file__).resolve().parents[2]
        golden = json.loads((root / "data" / "golden.json").read_text())
        print("GOLDEN DATASET CASES:", len(golden["cases"]))
        for case in golden["cases"]:
            print(f"GOLDEN {case['id']}: query={case['query']} relevant={','.join(case['relevant'])}")
        return
    if args.case in {"naive-report", "lexical-report"}:
        show_report(args.case.split("-")[0])
        return
    mode, case_id = args.case.split("-", 1)
    if mode not in {"naive", "lexical"}:
        raise SystemExit(f"unknown case: {args.case}")
    show_ranking(mode, case_id)


if __name__ == "__main__":
    main()
