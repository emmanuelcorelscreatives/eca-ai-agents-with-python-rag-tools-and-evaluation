from pydantic import BaseModel, Field


class DeskAnswer(BaseModel):
    topic: str = Field(description="Knowledge topic that was looked up")
    answer: str = Field(description="Answer copied from the injected knowledge base")
    source: str = Field(description="Desk that supplied the knowledge")
