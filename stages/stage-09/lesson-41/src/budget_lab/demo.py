"""Print the budget report or the prompt-cache lookups."""

from __future__ import annotations

import argparse

from budget_lab.report import cache_demo, load_budget, score_all


def show_runs() -> None:
    budget = load_budget()
    print("BUDGET FILE: data/budget.json")
    print(f"LATENCY BUDGET MS: {budget['latency_budget_ms']}")
    print(f"COST BUDGET USD: {budget['cost_budget_usd']:.6f}")
    rates = budget["rates_per_million_usd"]
    print(f"RATE INPUT: {rates['input']:.2f} USD PER MILLION")
    print(f"RATE CACHED INPUT: {rates['cached_input']:.2f} USD PER MILLION")
    print(f"RATE OUTPUT: {rates['output']:.2f} USD PER MILLION")
    print(f"SHARED PREFIX: {budget['shared_prefix']}")
    for run in budget["runs"]:
        print(
            f"RUN {run['id']}: latency {run['latency_ms']} ms, "
            f"input {run['input_tokens']}, cached {run['cached_tokens']}, output {run['output_tokens']}"
        )


def show_report() -> None:
    rows = score_all()
    print(f"BUDGET REPORT RUNS: {len(rows)}")
    for row in rows:
        print(f"RUN {row['id']}")
        print(f"  LATENCY MS: {row['latency_ms']} / {row['latency_budget_ms']}")
        print(f"  LATENCY PASS: {str(row['latency_pass']).lower()}")
        print(f"  TOKENS: input {row['input_tokens']}, cached {row['cached_tokens']}, output {row['output_tokens']}")
        print(f"  COST USD: {row['cost_usd']:.6f} / {row['cost_budget_usd']:.6f}")
        print(f"  COST PASS: {str(row['cost_pass']).lower()}")
        print(f"  WITHIN BUDGET: {str(row['within_budget']).lower()}")
    cold = next(row for row in rows if row["id"] == "cold")
    warm = next(row for row in rows if row["id"] == "warm")
    saved = round(cold["cost_usd"] - warm["cost_usd"], 6)
    print(f"CACHE SAVINGS USD: {saved:.6f}")


def show_cache() -> None:
    result = cache_demo()
    print(f"SHARED PREFIX: {result['prefix']}")
    print(f"CACHE KEY: {result['key'][:16]}")
    print(f"FIRST LOOKUP HIT: {str(result['first_lookup_hit']).lower()}")
    print(f"SECOND LOOKUP HIT: {str(result['second_lookup_hit']).lower()}")
    print(f"CHANGED PREFIX HIT: {str(result['changed_prefix_hit']).lower()}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True, choices=["runs", "report", "cache"])
    args = parser.parse_args()
    if args.case == "runs":
        show_runs()
    elif args.case == "report":
        show_report()
    else:
        show_cache()


if __name__ == "__main__":
    main()
