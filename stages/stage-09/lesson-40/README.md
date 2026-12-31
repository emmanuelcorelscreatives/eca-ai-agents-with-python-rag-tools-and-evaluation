# Lesson 40: OpenTelemetry GenAI Tracing & PII-Safe Sanitized Logs

This lesson continues Stage 9, Evaluation, Tracing & Reliability Engineering. It builds traced agent spans with sanitized logs.

Lesson 39 scored the trajectory. This lesson records one agent run as OpenTelemetry GenAI spans, and it removes personal data from the log and from the stored span attributes.

The lab is local, deterministic, and offline. It uses OpenTelemetry SDK 1.46.2 and an in-memory span exporter, so no collector is required.

The user message asks for a refund for order A-1042. It also includes an email address, a phone number, and a card number.

- The naive log keeps the email, the phone number, and the card number.
- The sanitized log replaces them with `[REDACTED_EMAIL]`, `[REDACTED_PHONE]`, and `[REDACTED_CARD]`, and it keeps order A-1042.
- The trace has four spans. The parent is `invoke_agent refund-agent`. The children are `chat local-mock`, `execute_tool lookup_order`, and `execute_tool check_refund_policy`.
- The raw chat span keeps the email in `gen_ai.input.messages`. The sanitized chat span redacts it, and the tool names stay.

## Run

```bash
cd stages/stage-09/lesson-40
uv sync
uv run python -m trace_lab.demo --case request
uv run python -m trace_lab.demo --case logs
uv run python -m trace_lab.demo --case raw-trace
uv run python -m trace_lab.demo --case sanitized-trace
uv run pytest -q
```

## Files

- `data/request.json` — the conversation id, the order id, and the user message
- `src/trace_lab/sanitize.py` — redact email, phone, and card patterns
- `src/trace_lab/tracing.py` — OpenTelemetry GenAI spans and the naive and sanitized logs
- `src/trace_lab/demo.py` — printed request, logs, and traces
- `tests/test_trace_lab.py` — six pytest locks
