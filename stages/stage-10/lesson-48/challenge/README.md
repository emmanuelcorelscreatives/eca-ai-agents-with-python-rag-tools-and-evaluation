# Lesson 48 Challenge — Add a Latency & Span-Count Budget Gate

1. Add a `max_spans` check in `src/capstone_pilot/ci_gate.py` ensuring blocked prompt-injection requests export fewer than 4 spans (proving `mcp.search_kb` and `hitl.check` never ran).
2. Add a new red-team test case to `promptfooconfig.yaml` that tests a second customer email address and asserts it is redacted in spans.
3. Re-run `uv run python -m capstone_pilot.demo --case runbook` and `uv run pytest -q`.
