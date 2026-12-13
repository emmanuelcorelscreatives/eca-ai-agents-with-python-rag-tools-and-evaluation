AI Agents with Python: RAG, Tools and Evaluation — Lesson 18: Milestone 1: Deliver a Typed Response Layer
Resource: response_layer.py
Purpose: Complete, provider-neutral typed response boundary for the local demonstration.

from dataclasses import dataclass
from typing import Callable, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Claim(Contract):
    text: str = Field(min_length=1)
    source_ids: list[str]


class Answer(Contract):
    state: Literal["answered", "needs_information"]
    claims: list[Claim]
    missing_information: list[str]

    @model_validator(mode="after")
    def check_state(self):
        if self.state == "answered" and not self.claims:
            raise ValueError("answered results need claims")
        if self.state == "needs_information" and (
            self.claims or not self.missing_information
        ):
            raise ValueError("needs_information requires a question and no claims")
        return self


@dataclass(frozen=True)
class ProviderReply:
    text: str | None
    refusal: bool = False
    incomplete: bool = False


@dataclass(frozen=True)
class Success:
    value: Answer


ErrorCode = Literal[
    "refused",
    "incomplete",
    "invalid_output",
    "timed_out",
    "provider_unavailable",
]


@dataclass(frozen=True)
class ControlledError:
    code: ErrorCode
    message: str


class ProviderTransportError(RuntimeError):
    pass


def run_adapter(client: Callable[[], ProviderReply]) -> Success | ControlledError:
    try:
        reply = client()
    except TimeoutError:
        return ControlledError("timed_out", "The answer request timed out.")
    except ProviderTransportError:
        return ControlledError(
            "provider_unavailable", "The answer service is unavailable."
        )

    if reply.refusal:
        return ControlledError("refused", "The request was declined.")
    if reply.incomplete:
        return ControlledError("incomplete", "The answer was not completed.")
    if not isinstance(reply.text, str) or not reply.text.strip():
        return ControlledError("invalid_output", "No valid answer was returned.")

    try:
        answer = Answer.model_validate_json(reply.text)
    except ValidationError:
        return ControlledError("invalid_output", "No valid answer was returned.")

    return Success(value=answer)


Verified course plan date: 2026-10-23