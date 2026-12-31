# Lesson 41: Latency & Token Cost Budgets and Prompt Caching

This lesson continues Stage 9, Evaluation, Tracing & Reliability Engineering. It builds a cost and latency budget report and a local prompt cache.

Lesson 40 recorded one agent run as OpenTelemetry GenAI spans. This lesson checks whether recorded runs stayed inside a latency budget and inside a token cost budget.

The lab is local, deterministic, and offline. The token counts, latencies, and rates are fixed lab values. No model API is called.

- The latency budget is 1200 milliseconds. The cost budget is 0.002000 dollars.
- Cold costs 0.001080 dollars and stays within both budgets.
- Warm has 1500 cached input tokens, costs 0.000465 dollars, and stays within both budgets.
- Slow takes 1650 milliseconds, so latency fails, while its cost still passes.
- Expensive finishes in 1100 milliseconds, so latency passes, while its cost of 0.004200 dollars fails.
- Cache savings are 0.000615 dollars. The first cache lookup misses, the second lookup of the same prefix hits, and a changed prefix misses.

## Run

```bash
cd stages/stage-09/lesson-41
uv sync
uv run python -m budget_lab.demo --case runs
uv run python -m budget_lab.demo --case report
uv run python -m budget_lab.demo --case cache
uv run pytest -q
```

## Files

- `data/budget.json` — latency budget, cost budget, lab rates, shared prefix, and four recorded runs
- `src/budget_lab/report.py` — token cost, latency and cost checks, and the cache demo
- `src/budget_lab/cache.py` — local prompt cache keyed by the shared prefix hash
- `src/budget_lab/demo.py` — printed runs, budget report, and cache lookups
- `tests/test_budget_lab.py` — six pytest locks
