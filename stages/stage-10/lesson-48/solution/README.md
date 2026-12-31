# Lesson 48 Solution Notes

- `telemetry.py` runs `scrub_pii()` before setting `helpdesk.question` and `guard.output`, so raw customer emails never reach the exporter.
- Prompt-injection inputs short-circuit immediately after `guard.input`, skipping both `mcp.search_kb` and `hitl.check`.
- `ci_gate.py` returns `decision: "GO"` only when DeepEval, Promptfoo, OpenTelemetry, and `PILOT_RUNBOOK.md` all pass.
