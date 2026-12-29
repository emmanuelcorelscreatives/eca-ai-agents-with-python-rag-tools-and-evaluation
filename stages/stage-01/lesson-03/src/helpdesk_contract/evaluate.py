"""Run the acceptance contract against one or more candidate runs and apply the failure budget.

Usage:
  uv run python -m helpdesk_contract.evaluate candidates/naive_runs.json
  uv run python -m helpdesk_contract.evaluate candidates/naive_runs.json candidates/rag_runs.json candidates/agent_runs.json
  uv run python -m helpdesk_contract.evaluate candidates/naive_runs.json --verbose
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from helpdesk_contract.checks import (
    BLUEPRINT_PATH, CHECKS, CONTRACT_PATH, CheckResult, load_corpus_index, load_json,
)

SEVERITIES = ("critical", "major", "minor")


def evaluate_runs(runs: list[dict], contract: dict, docs: dict, bp: dict) -> list[dict]:
    """Apply every criterion to every answer. One row per (answer, criterion)."""
    rows = []
    for run in runs:
        for crit in contract["criteria"]:
            result: CheckResult = CHECKS[crit["check"]](run, docs, bp)
            rows.append({"qid": run["qid"], "criterion": crit["id"], "name": crit["name"],
                         "severity": crit["severity"], "passed": result.passed, "reason": result.reason})
    return rows


def budget_report(rows: list[dict], contract: dict) -> dict:
    failures = {s: sum(1 for r in rows if not r["passed"] and r["severity"] == s) for s in SEVERITIES}
    budget = contract["failure_budget"]
    over = {s: failures[s] > budget[s] for s in SEVERITIES}
    return {"failures": failures, "budget": {s: budget[s] for s in SEVERITIES},
            "over_budget": over, "accepted": not any(over.values())}


def print_candidate(path: Path, rows: list[dict], report: dict, verbose: bool) -> None:
    qids = list(dict.fromkeys(r["qid"] for r in rows))
    crits = list(dict.fromkeys(r["criterion"] for r in rows))
    print(f"=== {path.name}: {len(qids)} answers x {len(crits)} criteria = {len(rows)} checks ===")
    print("        " + "  ".join(f"{c:<5}" for c in crits))
    for q in qids:
        cells = []
        for c in crits:
            row = next(r for r in rows if r["qid"] == q and r["criterion"] == c)
            cells.append(f"{'PASS' if row['passed'] else 'FAIL':<5}")
        print(f"  {q:<5} " + "  ".join(cells))
    fails = [r for r in rows if not r["passed"]]
    if fails:
        print("  Failures:")
        for r in fails if verbose else fails[:12]:
            print(f"    {r['qid']} {r['criterion']} [{r['severity']}] {r['name']}: {r['reason']}")
        if not verbose and len(fails) > 12:
            print(f"    ... {len(fails) - 12} more (use --verbose)")
    f, b = report["failures"], report["budget"]
    print("  Failure budget: " + " | ".join(
        f"{s} {f[s]} failed, budget {b[s]}{'' if f[s] <= b[s] else ' -> OVER'}" for s in SEVERITIES))
    print(f"  VERDICT: {'ACCEPTED' if report['accepted'] else 'REJECTED'}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="+", type=Path)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args(argv)
    contract = load_json(CONTRACT_PATH)
    bp = load_json(BLUEPRINT_PATH)
    docs = load_corpus_index()
    all_accepted = True
    for path in args.runs:
        rows = evaluate_runs(load_json(path), contract, docs, bp)
        report = budget_report(rows, contract)
        print_candidate(path, rows, report, args.verbose)
        print()
        all_accepted = all_accepted and report["accepted"]
    return 0 if all_accepted else 1


if __name__ == "__main__":
    sys.exit(main())
