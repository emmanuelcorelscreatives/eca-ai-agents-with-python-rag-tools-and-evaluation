"""Retry delays with exponential backoff and fixed jitter."""

from __future__ import annotations

JITTER = (0.05, 0.03)


class ModelError(Exception):
    def __init__(self, message: str, delays: list[float] | None = None) -> None:
        super().__init__(message)
        self.delays = delays or []


def backoff_delay(retry_index: int, base: float = 0.2) -> float:
    jitter = JITTER[retry_index]
    return round(base * (2 ** retry_index) + jitter, 2)


def call_with_retry(call, max_attempts: int = 3) -> tuple[str, int, list[float]]:
    delays: list[float] = []
    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            return call(), attempt, delays
        except ModelError as exc:
            last_error = exc
            if attempt < max_attempts:
                delays.append(backoff_delay(attempt - 1))
    raise ModelError(str(last_error), delays)
