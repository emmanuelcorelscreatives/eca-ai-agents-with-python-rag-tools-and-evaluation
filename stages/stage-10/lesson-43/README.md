# Lesson 43: Packaging the Agent Behind a Typed FastAPI Streaming Service with Health Checks

This lesson opens Stage 10, Restricted Pilot Deployment & End-to-End Capstone. It builds a FastAPI service with streaming responses.

Lesson 42 finished Stage 9 by blocking a prompt regression. This lesson puts the refund agent behind a typed FastAPI service, adds a health check, and streams the answer in chunks.

The lab is local and deterministic. The demo calls the app through the FastAPI test client.

- The script prints `no, the window is 30 days`, but health check, typed request, and streaming are none.
- `GET /health` returns status 200, status ok, and service refund-agent.
- An empty question returns status 422, string_too_short.
- The typed ask returns status 200, answer `no, the window is 30 days`, and source refund-agent.
- The stream returns six chunks. Joined together, they equal `no, the window is 30 days`.

## Run

```bash
cd stages/stage-10/lesson-43
uv sync
uv run python -m pilot_api.naive
uv run python -m pilot_api.demo --case health
uv run python -m pilot_api.demo --case invalid
uv run python -m pilot_api.demo --case ask
uv run python -m pilot_api.demo --case stream
uv run pytest -q
```

## Files

- `src/pilot_api/agent.py` — deterministic refund answer
- `src/pilot_api/schemas.py` — typed request and response models
- `src/pilot_api/app.py` — health check, typed ask, and streaming ask
- `src/pilot_api/naive.py` — script with no service contract
- `src/pilot_api/demo.py` — printed health, validation, ask, and stream results
- `tests/test_pilot_api.py` — six pytest locks
