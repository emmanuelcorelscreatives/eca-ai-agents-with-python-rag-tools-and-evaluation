"""Circuit breaker with closed, open, and half-open states."""

from __future__ import annotations

from pilot_guard.clock import Clock


class CircuitBreaker:
    def __init__(self, failure_threshold: int, cooldown: float, clock: Clock) -> None:
        self.failure_threshold = failure_threshold
        self.cooldown = cooldown
        self.clock = clock
        self.state = "closed"
        self.failures = 0
        self.opened_at = 0.0
        self.last_decision = "allow"

    def before_call(self) -> str:
        if self.state == "open":
            if self.clock.time() - self.opened_at >= self.cooldown:
                self.state = "half-open"
                self.last_decision = "probe"
                return "probe"
            self.last_decision = "blocked"
            return "blocked"
        self.last_decision = "allow"
        return "allow"

    def record_success(self) -> None:
        self.failures = 0
        self.state = "closed"

    def record_failure(self) -> None:
        if self.state == "half-open":
            self.state = "open"
            self.opened_at = self.clock.time()
            return
        self.failures += 1
        if self.failures >= self.failure_threshold:
            self.state = "open"
            self.opened_at = self.clock.time()
