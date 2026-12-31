# Lesson 44: Rate Limits, Circuit Breakers & Graceful Degradation

This lesson adds protective limits around model and tool calls inside the FastAPI pilot service from Lesson 43.

Lesson 42 blocked a regression in continuous integration. This lesson protects live requests while the service is running.

The lab is local and deterministic. A manual clock controls token refill and circuit cooldown. The demo calls the app through the FastAPI test client.

- The unprotected burst returns status 200 four times. Rate limit, circuit breaker, and fallback are none.
- Alpha request 3 returns status 429, source rate-limit.
- Beta request 1 still returns status 200 after alpha is limited.
- Two failed requests open the circuit. The blocked request returns `please try again shortly` with attempts 0.
- After the cooldown, the probe decision is probe, and the circuit closes.
- The flaky request succeeds on attempt 2 after a delay of 0.25.

## Run

```bash
cd stages/stage-10/lesson-44
uv sync
uv run python -m pilot_guard.naive
uv run python -m pilot_guard.demo --case rate
uv run python -m pilot_guard.demo --case tenant
uv run python -m pilot_guard.demo --case breaker
uv run python -m pilot_guard.demo --case halfopen
uv run python -m pilot_guard.demo --case retry
uv run pytest -q
```

## Files

- `src/pilot_guard/limiter.py` — per-tenant token bucket
- `src/pilot_guard/breaker.py` — closed, open, and half-open circuit breaker
- `src/pilot_guard/retry.py` — retries with backoff and jitter
- `src/pilot_guard/app.py` — protected FastAPI ask route
- `src/pilot_guard/naive.py` — unprotected burst
- `src/pilot_guard/demo.py` — printed rate-limit, breaker, and retry results
- `tests/test_pilot_guard.py` — six pytest locks
