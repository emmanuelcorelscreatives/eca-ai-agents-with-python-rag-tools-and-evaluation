# Stage 2, Lesson 8: Handling Refusals, Truncation, Validation Retries & Separating Valid JSON from True Content

This lab is a bounded retry loop for scripted help-desk model replies. It treats a refusal, a truncated reply, a schema failure, and a well-formed but untrue citation as different outcomes.

## Run

```bash
cd stages/stage-02/lesson-08
uv sync
uv run python naive/naive_handler.py --case refusal.json
uv run python -m helpdesk_retries.demo --case refusal.json
uv run python -m helpdesk_retries.demo --case truncated_then_valid.json
uv run python -m helpdesk_retries.demo --case invalid_then_valid.json
uv run python -m helpdesk_retries.demo --case well_formed_wrong.json
uv run python -m helpdesk_retries.demo --case wrong_then_true.json
uv run python -m helpdesk_retries.demo --case always_invalid.json
uv run python -m helpdesk_retries.demo --case valid_true.json
uv run pytest -v
```

The replies are offline scripted cases in `samples/`. The source documents in `sources/` are the content check: a citation quote must match the named span.
