from budget_lab.report import cache_demo, load_budget, score_all


def by_id():
    return {row["id"]: row for row in score_all()}


def test_budget_file_has_four_runs():
    budget = load_budget()
    assert [run["id"] for run in budget["runs"]] == ["cold", "warm", "slow", "expensive"]
    assert budget["latency_budget_ms"] == 1200
    assert budget["cost_budget_usd"] == 0.002


def test_cold_run_is_within_both_budgets():
    row = by_id()["cold"]
    assert row["cost_usd"] == 0.001080
    assert row["latency_pass"] is True
    assert row["cost_pass"] is True
    assert row["within_budget"] is True


def test_warm_cached_run_costs_less_than_the_cold_run():
    rows = by_id()
    assert rows["warm"]["cached_tokens"] == 1500
    assert rows["warm"]["cost_usd"] == 0.000465
    assert rows["warm"]["cost_usd"] < rows["cold"]["cost_usd"]
    assert rows["warm"]["latency_ms"] == 420
    assert rows["warm"]["within_budget"] is True


def test_slow_run_fails_latency_and_expensive_run_fails_cost():
    rows = by_id()
    assert rows["slow"]["latency_ms"] == 1650
    assert rows["slow"]["latency_pass"] is False
    assert rows["slow"]["cost_pass"] is True
    assert rows["slow"]["within_budget"] is False
    assert rows["expensive"]["cost_usd"] == 0.004200
    assert rows["expensive"]["latency_pass"] is True
    assert rows["expensive"]["cost_pass"] is False
    assert rows["expensive"]["within_budget"] is False


def test_prompt_cache_hits_only_the_same_prefix():
    result = cache_demo()
    assert result["first_lookup_hit"] is False
    assert result["second_lookup_hit"] is True
    assert result["changed_prefix_hit"] is False


def test_cache_savings_match_the_cold_minus_warm_cost():
    rows = by_id()
    assert round(rows["cold"]["cost_usd"] - rows["warm"]["cost_usd"], 6) == 0.000615
