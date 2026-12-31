"""Score recorded agent runs against latency and token-cost budgets."""

from __future__ import annotations

import json
from pathlib import Path

from budget_lab.cache import PromptCache

DATA = Path(__file__).resolve().parents[2] / "data" / "budget.json"


def load_budget() -> dict:
    return json.loads(DATA.read_text())


def run_cost(run: dict, rates: dict) -> float:
    cached = run["cached_tokens"]
    uncached = run["input_tokens"] - cached
    cost = (
        uncached / 1_000_000 * rates["input"]
        + cached / 1_000_000 * rates["cached_input"]
        + run["output_tokens"] / 1_000_000 * rates["output"]
    )
    return round(cost, 6)


def score_run(run: dict, budget: dict) -> dict:
    cost = run_cost(run, budget["rates_per_million_usd"])
    latency_ok = run["latency_ms"] <= budget["latency_budget_ms"]
    cost_ok = cost <= budget["cost_budget_usd"]
    return {
        "id": run["id"],
        "latency_ms": run["latency_ms"],
        "latency_budget_ms": budget["latency_budget_ms"],
        "latency_pass": latency_ok,
        "input_tokens": run["input_tokens"],
        "cached_tokens": run["cached_tokens"],
        "output_tokens": run["output_tokens"],
        "cost_usd": cost,
        "cost_budget_usd": budget["cost_budget_usd"],
        "cost_pass": cost_ok,
        "within_budget": latency_ok and cost_ok,
    }


def score_all() -> list[dict]:
    budget = load_budget()
    return [score_run(run, budget) for run in budget["runs"]]


def cache_demo() -> dict:
    budget = load_budget()
    prefix = budget["shared_prefix"]
    cache = PromptCache()
    first_hit = cache.lookup(prefix)
    key = cache.store(prefix)
    second_hit = cache.lookup(prefix)
    other_hit = cache.lookup(prefix + " Different policy.")
    return {
        "prefix": prefix,
        "key": key,
        "first_lookup_hit": first_hit,
        "second_lookup_hit": second_hit,
        "changed_prefix_hit": other_hit,
    }
