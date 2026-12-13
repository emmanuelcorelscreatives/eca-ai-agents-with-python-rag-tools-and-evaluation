AI Agents with Python: RAG, Tools and Evaluation — Lesson 70: Simulate External Failures
Resource: app/failures.py
Purpose: Runnable example of explicit outcomes at three external-call boundaries.

from dataclasses import dataclass


@dataclass(frozen=True)
class Outcome:
    state: str
    message: str
    draft_version: int | None = None


@dataclass
class Draft:
    id: str
    version: int
    status: str
    payload: dict[str, str]


class EmbeddingError(Exception):
    pass


class TicketAdapterError(Exception):
    pass


def answer(question, model):
    try:
        text = model(question, timeout=3)
    except TimeoutError:
        return Outcome("retry_later", "Answer temporarily unavailable.")
    return Outcome("answered", text)


def retrieve(question, embed, index):
    try:
        vector = embed(question)
    except (EmbeddingError, TimeoutError):
        return Outcome("retrieval_unavailable", "Search temporarily unavailable.")
    return Outcome("retrieved", index(vector))


def submit_ticket(draft_id, drafts, adapter):
    draft = drafts[draft_id]
    if draft.status != "approved":
        return Outcome("not_submittable", "Draft needs review.", draft.version)
    try:
        adapter.submit(
            draft.payload,
            idempotency_key=f"{draft.id}:{draft.version}",
        )
    except (TicketAdapterError, TimeoutError):
        draft.status = "submission_unknown"
        return Outcome(
            "submission_unknown",
            "Check destination before retry.",
            draft.version,
        )
    draft.status = "submitted"
    return Outcome("submitted", "Ticket submitted.", draft.version)


Verified course plan date: 2026-10-23