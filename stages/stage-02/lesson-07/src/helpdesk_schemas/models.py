"""Pydantic v2 schemas that reject malformed help-desk model output."""

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Citation(BaseModel):
    """One quoted span from a retrieved help-desk document."""

    model_config = ConfigDict(extra="forbid")

    source_id: str = Field(min_length=1)
    quote: str = Field(min_length=1)
    start: int = Field(ge=0)
    end: int = Field(gt=0)

    @model_validator(mode="after")
    def end_after_start(self) -> "Citation":
        if self.end <= self.start:
            raise ValueError("end must be greater than start")
        return self


class Answer(BaseModel):
    """A grounded answer, or an explicit abstention with no citations."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1)
    citations: list[Citation]
    confidence: float = Field(ge=0, le=1)
    abstained: bool = False

    @model_validator(mode="after")
    def citation_rule(self) -> "Answer":
        if not self.abstained and len(self.citations) == 0:
            raise ValueError("a grounded answer needs at least one citation")
        if self.abstained and self.citations:
            raise ValueError("an abstention must not cite a source")
        return self


class Category(str, Enum):
    vpn = "vpn"
    printer = "printer"
    software = "software"
    access = "access"


class Priority(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"


class Ticket(BaseModel):
    """A ticket draft that carries one validated answer."""

    model_config = ConfigDict(extra="forbid")

    ticket_id: str = Field(pattern=r"^HD-[0-9]{4}$")
    category: Category
    priority: Priority
    summary: str = Field(min_length=8, max_length=160)
    answer: Answer
