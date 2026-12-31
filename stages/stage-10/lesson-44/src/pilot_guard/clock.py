"""A manual clock so rate limits and circuit cooldowns stay deterministic."""

from __future__ import annotations


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def time(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds
