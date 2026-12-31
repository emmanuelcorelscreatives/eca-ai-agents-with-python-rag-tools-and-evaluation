"""Typed request and response models for the pilot service."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1)


class AskResponse(BaseModel):
    answer: str
    source: str


class HealthResponse(BaseModel):
    status: str
    service: str
