"""Lesson 7 answer schema, reused so Lesson 8 can judge shape separately from truth."""

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Citation(BaseModel):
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
