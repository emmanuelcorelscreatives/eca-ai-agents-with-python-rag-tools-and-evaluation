AI Agents with Python: RAG, Tools and Evaluation — Lesson 87: Complete Grounded Answers and Ticket Drafting
Resource: grounded_demo.py
Purpose: Runnable synthetic example connecting validated candidate answers, authorized references, and an incomplete ticket preview. Run with python grounded_demo.py in the course environment with Pydantic installed.

import json
from typing import Literal

from pydantic import BaseModel, ValidationError


class Claim(BaseModel):
    text: str
    source_ids: list[str]


class AnswerCandidate(BaseModel):
    state: Literal["answered", "needs_clarification", "insufficient_evidence"]
    claims: list[Claim]
    missing_information: list[str]


class TicketCandidate(BaseModel):
    title: str
    description: str
    device_identifier: str | None
    failure_time: str | None
    source_ids: list[str]


# Synthetic, already-authorized evidence for this one request.
AUTHORIZED_EVIDENCE = {
    "DOC-ACCESS-7#p2": {
        "title": "Support access guide",
        "location": "section 2",
        "text": "To request VPN access, open the Access Portal and choose VPN Access.",
    },
    "DOC-SUPPORT-2#s3": {
        "title": "Support intake guide",
        "location": "section 3",
        "text": "For connection failures, include the device identifier and failure time in a support ticket.",
    },
}

# Sample candidate values, not a live model response.
ANSWER_CANDIDATE = {
    "state": "answered",
    "claims": [
        {
            "text": "To request VPN access, open the Access Portal and choose VPN Access.",
            "source_ids": ["DOC-ACCESS-7#p2"],
        }
    ],
    "missing_information": [],
}

TICKET_CANDIDATE = {
    "title": "VPN connection failure",
    "description": "VPN connection fails on my laptop.",
    "device_identifier": None,
    "failure_time": None,
    "source_ids": ["DOC-SUPPORT-2#s3"],
}


def resolve(source_ids: list[str]) -> list[dict[str, str]]:
    if not source_ids or any(source_id not in AUTHORIZED_EVIDENCE for source_id in source_ids):
        raise ValueError("unresolved_authorized_source")
    return [
        {
            "id": source_id,
            "title": AUTHORIZED_EVIDENCE[source_id]["title"],
            "location": AUTHORIZED_EVIDENCE[source_id]["location"],
        }
        for source_id in dict.fromkeys(source_ids)
    ]


def assemble_answer(raw: dict) -> dict:
    try:
        answer = AnswerCandidate.model_validate(raw, strict=True)
        if answer.state == "answered" and not answer.claims:
            raise ValueError("answered_without_claim")
        references = []
        for claim in answer.claims:
            references.extend(resolve(claim.source_ids))
            # Fixture-only exact-text check; retain the project's real support check.
            if not any(
                claim.text.strip() == AUTHORIZED_EVIDENCE[source_id]["text"]
                for source_id in claim.source_ids
            ):
                raise ValueError("claim_not_supported_by_fixture")
        unique_references = list({ref["id"]: ref for ref in references}.values())
        return {**answer.model_dump(), "references": unique_references}
    except (ValidationError, ValueError):
        return {"state": "controlled_error", "reason": "answer_not_renderable"}


def assemble_ticket(raw: dict) -> dict:
    try:
        draft = TicketCandidate.model_validate(raw, strict=True)
        sources = resolve(draft.source_ids)
    except (ValidationError, ValueError):
        return {"status": "controlled_error", "reason": "draft_not_renderable"}

    missing = []
    if not draft.device_identifier or not draft.device_identifier.strip():
        missing.append("device identifier")
    if not draft.failure_time or not draft.failure_time.strip():
        missing.append("failure time")

    return {
        "destination": "Internal help desk queue",
        "title": draft.title,
        "description": draft.description,
        "device_identifier": draft.device_identifier,
        "failure_time": draft.failure_time,
        "sources": sources,
        "missing_information": missing,
        "status": "needs_information" if missing else "ready_for_review",
        "submitted": False,
    }


if __name__ == "__main__":
    result = {
        "answer": assemble_answer(ANSWER_CANDIDATE),
        "ticket_preview": assemble_ticket(TICKET_CANDIDATE),
    }
    print(json.dumps(result, indent=2))


Verified course plan date: 2026-10-23