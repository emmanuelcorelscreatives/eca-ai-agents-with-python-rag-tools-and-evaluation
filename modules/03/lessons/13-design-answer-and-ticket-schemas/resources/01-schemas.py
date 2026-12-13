AI Agents with Python: RAG, Tools and Evaluation — Lesson 13: Design Answer and Ticket Schemas
Resource: schemas.py
Purpose: Complete typed answer and ticket schema module for the help-desk project.

from __future__ import annotations

from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field


SourceId = Annotated[
    str,
    Field(description="Identifier for a retrieved passage known to the application."),
]


class AnswerState(str, Enum):
    ANSWERED = "answered"
    PARTIAL = "partial"
    NEEDS_CLARIFICATION = "needs_clarification"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    CONFLICTING_EVIDENCE = "conflicting_evidence"
    ACCESS_DENIED = "access_denied"


class Claim(BaseModel):
    claim_id: str
    text: str
    source_ids: list[SourceId]


class MissingInformation(BaseModel):
    field_name: str
    reason: str
    question_for_user: str | None = None


class TicketPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class TicketDraft(BaseModel):
    summary: str
    description: str
    category: str | None = None
    proposed_queue: str | None = None
    proposed_priority: TicketPriority | None = None
    source_ids: list[SourceId] = Field(default_factory=list)
    missing_information: list[MissingInformation] = Field(default_factory=list)


class AssistantResult(BaseModel):
    state: AnswerState
    answer_text: str | None = None
    claims: list[Claim] = Field(default_factory=list)
    missing_information: list[MissingInformation] = Field(default_factory=list)
    ticket_draft: TicketDraft | None = None


Verified course plan date: 2026-10-23