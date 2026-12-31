"""FastAPI service with a per-tenant token bucket, a circuit breaker, and a fallback."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from pilot_guard.breaker import CircuitBreaker
from pilot_guard.clock import Clock
from pilot_guard.limiter import TenantLimiter
from pilot_guard.model import Model
from pilot_guard.retry import ModelError, call_with_retry
from pilot_guard.schemas import AskRequest, AskResponse

clock = Clock()
limiter = TenantLimiter(capacity=2, refill_per_second=1, clock=clock)
breaker = CircuitBreaker(failure_threshold=2, cooldown=5, clock=clock)
model = Model()
FALLBACK = "please try again shortly"

app = FastAPI(title="Refund Agent Pilot Guard")


def reset() -> None:
    global limiter, breaker
    clock.now = 0.0
    limiter = TenantLimiter(capacity=2, refill_per_second=1, clock=clock)
    breaker = CircuitBreaker(failure_threshold=2, cooldown=5, clock=clock)
    model.set_mode("ok")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "refund-agent", "circuit": breaker.state}


@app.post("/ask")
def ask(body: AskRequest):
    if not limiter.allow(body.tenant):
        return JSONResponse(
            status_code=429,
            content={
                "answer": "rate limit exceeded",
                "source": "rate-limit",
                "circuit": breaker.state,
                "attempts": 0,
                "delays": [],
                "tenant": body.tenant,
            },
        )
    decision = breaker.before_call()
    if decision == "blocked":
        return AskResponse(
            answer=FALLBACK,
            source="fallback",
            circuit=breaker.state,
            attempts=0,
            delays=[],
        )
    try:
        text, attempts, delays = call_with_retry(lambda: model.complete(body.question))
    except ModelError as exc:
        breaker.record_failure()
        return AskResponse(
            answer=FALLBACK,
            source="fallback",
            circuit=breaker.state,
            attempts=3,
            delays=exc.delays,
        )
    breaker.record_success()
    return AskResponse(
        answer=text,
        source="refund-agent",
        circuit=breaker.state,
        attempts=attempts,
        delays=delays,
    )
