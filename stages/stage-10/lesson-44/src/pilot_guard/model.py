"""A local model stand-in. It can succeed, fail, or fail once and then succeed."""

from __future__ import annotations

from pilot_guard.agent import answer
from pilot_guard.retry import ModelError


class Model:
    def __init__(self) -> None:
        self.mode = "ok"
        self.calls = 0

    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self.calls = 0

    def complete(self, question: str) -> str:
        self.calls += 1
        if self.mode == "fail":
            raise ModelError("model unavailable")
        if self.mode == "flaky" and self.calls == 1:
            raise ModelError("temporary model error")
        return answer(question)
