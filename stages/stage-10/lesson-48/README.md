# Lesson 48 — Capstone Part 3: Full DeepEval + Promptfoo CI Suite, OpenTelemetry Traces & Pilot Runbook (2027)

Stage 10, Lesson 48 (Final Lesson) of **AI Agents with Python (2027)** by Emmanuel Corels Academy.

## What You Build
- **DeepEval Quality Suite (`eval_suite.py`):** Deterministic faithfulness, citation grounding, and expected ticket-action scoring against golden help-desk cases with a `0.90` release threshold.
- **Promptfoo Red-Team & Regression Suite (`promptfooconfig.yaml` + `promptfoo_runner.py`):** Automated CI assertions blocking prompt injection, enforcing human-in-the-loop approval on damaged hardware, and proving customer emails never leak into trace spans.
- **OpenTelemetry Observability (`telemetry.py`):** Real `opentelemetry-api` + `opentelemetry-sdk` `InMemorySpanExporter` recording 5 structured spans (`helpdesk.request`, `guard.input`, `mcp.search_kb`, `hitl.check`, `guard.output`) with regex PII scrubbing before span attributes are stored.
- **Restricted Pilot Runbook & Unified CI Gate (`PILOT_RUNBOOK.md` + `ci_gate.py`):** Automated Go / No-Go release gate requiring DeepEval >= `0.90`, Promptfoo `3/3`, OpenTelemetry span verification, and all mandatory runbook sections.

## Run Locally
```bash
cd stages/stage-10/lesson-48
uv sync
uv run python -m capstone_pilot.naive
uv run python -m capstone_pilot.demo --case eval
uv run python -m capstone_pilot.demo --case promptfoo
uv run python -m capstone_pilot.demo --case trace
uv run python -m capstone_pilot.demo --case runbook
uv run pytest -q
```
