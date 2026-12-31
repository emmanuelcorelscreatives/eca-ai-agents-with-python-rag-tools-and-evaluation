"""Typed request and response models for the protected pilot service."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    tenant: str = Field(min_length=1)


class AskResponse(BaseModel):
    answer: str
    source: str
    circuit: str
    attempts: int
    delays: list[float]
