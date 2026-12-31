"""Per-tenant token bucket."""

from __future__ import annotations

from pilot_guard.clock import Clock


class TokenBucket:
    def __init__(self, capacity: float, refill_per_second: float, clock: Clock) -> None:
        self.capacity = capacity
        self.refill_per_second = refill_per_second
        self.clock = clock
        self.tokens = float(capacity)
        self.updated = clock.time()

    def allow(self) -> bool:
        now = self.clock.time()
        elapsed = now - self.updated
        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_per_second)
        self.updated = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


class TenantLimiter:
    def __init__(self, capacity: float, refill_per_second: float, clock: Clock) -> None:
        self.capacity = capacity
        self.refill_per_second = refill_per_second
        self.clock = clock
        self.buckets: dict[str, TokenBucket] = {}

    def allow(self, tenant: str) -> bool:
        bucket = self.buckets.get(tenant)
        if bucket is None:
            bucket = TokenBucket(self.capacity, self.refill_per_second, self.clock)
            self.buckets[tenant] = bucket
        return bucket.allow()
