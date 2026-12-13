AI Agents with Python: RAG, Tools and Evaluation — Lesson 16: Handle Refusal, Truncation and Invalid Output
Resource: response_guard.py
Purpose: Runnable, provider-shaped response fixtures and a bounded classifier demonstration.

from dataclasses import dataclass
from types import SimpleNamespace
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Answer(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    answer: str = Field(min_length=1)
    source_ids: list[str]


State = Literal[
    "answered", "refused", "incomplete", "invalid_output", "unavailable"
]


@dataclass(frozen=True)
class Outcome:
    state: State
    answer: Answer | None = None
    detail: str | None = None


def classify(response) -> Outcome:
    if response.status == "incomplete":
        details = response.incomplete_details
        reason = details.reason if details is not None else None
        return Outcome(state="incomplete", detail=reason)

    if response.status != "completed":
        return Outcome(state="unavailable")

    messages = [item for item in response.output if item.type == "message"]
    for item in messages:
        if any(part.type == "refusal" for part in item.content):
            return Outcome(state="refused")

    final_messages = [
        item for item in messages
        if getattr(item, "phase", None) in (None, "final_answer")
    ]
    if len(final_messages) != 1:
        return Outcome(state="invalid_output")

    message = final_messages[0]
    if message.status != "completed":
        return Outcome(state="incomplete")

    texts = [part.text for part in message.content if part.type == "output_text"]
    if len(texts) != 1:
        return Outcome(state="invalid_output")

    try:
        answer = Answer.model_validate_json(texts[0])
    except ValidationError:
        return Outcome(state="invalid_output")
    return Outcome(state="answered", answer=answer)


MAX_ATTEMPTS = 2


def deliver(call, case_name: str) -> Outcome:
    for attempt in range(1, MAX_ATTEMPTS + 1):
        outcome = classify(call())
        print(case_name, "attempt", attempt, outcome.state)
        retryable = (
            outcome.state == "invalid_output"
            or (
                outcome.state == "incomplete"
                and outcome.detail == "max_output_tokens"
            )
        )
        if not retryable or attempt == MAX_ATTEMPTS:
            return outcome
    raise AssertionError("The bounded loop must return")


def fixture(status: str, content_type: str, value: str, reason=None):
    part_fields = {"type": content_type}
    part_fields["refusal" if content_type == "refusal" else "text"] = value
    message = SimpleNamespace(
        type="message",
        phase="final_answer",
        status="completed" if status == "completed" else "incomplete",
        content=[SimpleNamespace(**part_fields)],
    )
    return SimpleNamespace(
        status=status,
        incomplete_details=(SimpleNamespace(reason=reason) if reason else None),
        output=[message],
    )


valid = fixture(
    "completed", "output_text",
    '{"answer":"Sample answer.","source_ids":["DOC-1"]}',
)
refused = fixture("completed", "refusal", "I cannot help with that.")
truncated = fixture(
    "incomplete", "output_text", '{"answer":"Partial',
    reason="max_output_tokens",
)
invalid = fixture("completed", "output_text", '{"answer":"Sample answer."}')


if __name__ == "__main__":
    cases = [
        ("valid", [valid]),
        ("refusal", [refused]),
        ("truncation_then_valid", [truncated, valid]),
        ("invalid_twice", [invalid, invalid]),
    ]
    for name, responses in cases:
        supplied = iter(responses)
        result = deliver(lambda: next(supplied), name)
        print(name, "final", result.state)


Verified course plan date: 2026-10-23