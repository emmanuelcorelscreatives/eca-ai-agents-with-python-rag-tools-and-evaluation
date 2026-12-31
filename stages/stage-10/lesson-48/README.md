# Lesson 48 — Capstone Part 3: Full DeepEval + Promptfoo CI Suite, OpenTelemetry Traces & Pilot Runbook (2027)

Stage 10, Lesson 48 (Final Lesson) of **AI Agents with Python (2027)** by Emmanuel Corels Academy.

## What You Build
- **Real DeepEval Deterministic Suite (`deepeval==4.3.7`, `eval_suite.py` + `tests/test_deepeval_suite.py`):** Uses `LLMTestCase`, `assert_test`, and offline deterministic `BaseMetric` subclasses (`CitationGroundingMetric`, `TicketActionMetric`) so CI stays fast, repeatable, and free of paid LLM judge calls.
- **Real Promptfoo Offline Red-Team & Regression Suite (`promptfoo@0.128.0`, `promptfooconfig.yaml` + `promptfoo_provider.py`):** Invokes our local `exec:uv run python -m capstone_pilot.promptfoo_provider` with `contains`, `not-contains`, and `javascript` assertions blocking prompt injection, enforcing HITL approval, and verifying zero PII in OpenTelemetry spans.
- **OpenTelemetry Observability (`telemetry.py`):** Real `opentelemetry-api` + `opentelemetry-sdk` `InMemorySpanExporter` exporting 5 structured spans (`helpdesk.request`, `guard.input`, `mcp.search_kb`, `hitl.check`, `guard.output`) with regex PII scrubbing before span attributes are stored.
- **Restricted Pilot Runbook, Unified CI Gate & GitHub Actions Workflow (`PILOT_RUNBOOK.md`, `ci_gate.py`, `.github/workflows/lesson48-capstone-ci.yml`):** Automated Go / No-Go release gate requiring DeepEval >= `0.90`, Promptfoo `3/3`, OpenTelemetry span verification, and all mandatory runbook sections.

## Run Locally
```bash
cd stages/stage-10/lesson-48
uv sync
uv run python -m capstone_pilot.naive
DEEPEVAL_TELEMETRY_OPT_OUT=YES uv run deepeval test run tests/test_deepeval_suite.py
PROMPTFOO_DISABLE_TELEMETRY=1 npx --yes promptfoo@0.128.0 eval --no-cache
uv run python -m capstone_pilot.demo --case trace
uv run python -m capstone_pilot.demo --case runbook
uv run pytest -q
```
