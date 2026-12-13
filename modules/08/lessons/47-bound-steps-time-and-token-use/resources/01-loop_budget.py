AI Agents with Python: RAG, Tools and Evaluation — Lesson 47: Bound Steps, Time and Token Use
Resource: loop_budget.py
Purpose: Runnable, standard-library-only simulation of per-request loop limits. Python documents the properties of the monotonic clock; stopping a wait does not by itself cancel work already running. ([docs.python.org](https://docs.python.org/3/library/time.html))

from dataclasses import dataclass
import time


@dataclass(frozen=True)
class Limits:
    max_steps: int
    max_model_calls: int
    max_tokens: int
    max_seconds: float
    max_output_tokens: int = 4


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def monotonic(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class FakeModel:
    def __init__(self, clock, delay=0, replies=("tool",)):
        self.clock = clock
        self.delay = delay
        self.replies = replies
        self.position = 0

    def input_token_upper_bound(self):
        return 6  # Enforced only by this fixed fake adapter.

    def respond(self, *, timeout, max_output_tokens):
        self.clock.advance(min(self.delay, timeout))
        if self.delay > timeout:
            raise TimeoutError("model deadline")
        reply = self.replies[min(self.position, len(self.replies) - 1)]
        self.position += 1
        return reply, 7  # Fake reported total usage; at most 6 + 4.


class FakeDispatcher:
    def __init__(self, clock, delay=0):
        self.clock = clock
        self.delay = delay

    def dispatch(self, proposed, *, timeout):
        self.clock.advance(min(self.delay, timeout))
        if self.delay > timeout:
            raise TimeoutError("tool deadline")
        return {"ok": True}  # Simulation, not a production dispatcher.


def run(limits, *, model_delay=0, tool_delay=0, replies=("tool",)):
    clock = FakeClock()
    model = FakeModel(clock, model_delay, replies)
    dispatcher = FakeDispatcher(clock, tool_delay)
    deadline = clock.monotonic() + limits.max_seconds
    steps = model_calls = tokens = 0

    def result(state, reason):
        return {"state": state, "reason": reason,
                "steps": steps, "model_calls": model_calls,
                "tokens": tokens}

    def remaining():
        return deadline - clock.monotonic()

    while True:
        left = remaining()
        if left <= 0:
            return result("stopped", "time")
        if steps >= limits.max_steps:
            return result("stopped", "steps")
        if model_calls >= limits.max_model_calls:
            return result("stopped", "model_calls")

        reserve = model.input_token_upper_bound() + limits.max_output_tokens
        if tokens + reserve > limits.max_tokens:
            return result("stopped", "tokens")

        model_calls += 1  # An attempted call consumes a call slot.
        try:
            reply, used = model.respond(
                timeout=left, max_output_tokens=limits.max_output_tokens
            )
        except TimeoutError:
            return result("stopped", "time")
        tokens += used
        if used > reserve:
            return result("stopped", "usage_violation")
        if remaining() <= 0:
            return result("stopped", "time")
        if reply == "done":
            return result("complete", None)

        left = remaining()
        if left <= 0:
            return result("stopped", "time")
        steps += 1  # Count the attempt, even if dispatch times out.
        try:
            dispatcher.dispatch("search", timeout=left)
        except TimeoutError:
            return result("stopped", "time")


if __name__ == "__main__":
    print("steps", run(Limits(2, 3, 24, 10)))
    print("tokens", run(Limits(5, 5, 10, 10)))
    print("time", run(Limits(5, 5, 40, 4),
                      model_delay=3, tool_delay=2))
    print("model_calls", run(Limits(5, 1, 40, 10)))
    print("complete", run(Limits(5, 5, 40, 10),
                          replies=("tool", "done")))


Verified course plan date: 2026-10-23