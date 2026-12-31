"""Typed request and response models for the cost-aware router."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    tenant: str = Field(min_length=1)


class AskResponse(BaseModel):
    answer: str
    model: str
    tier: str
    cost: float
    spent: float
    budget_limit: float
    alert: str
    downgraded: bool
