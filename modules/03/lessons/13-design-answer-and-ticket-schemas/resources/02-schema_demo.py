AI Agents with Python: RAG, Tools and Evaluation — Lesson 13: Design Answer and Ticket Schemas
Resource: schema_demo.py
Purpose: Runnable synthetic example that displays an answer and ticket proposal using the schema.

from helpdesk_ai.schemas import (
    AnswerState,
    AssistantResult,
    Claim,
    MissingInformation,
    TicketDraft,
)


missing_device = MissingInformation(
    field_name="device_type",
    reason="The request does not identify the device needed to choose the relevant procedure.",
    question_for_user="Are you using a managed laptop or a phone?",
)

result = AssistantResult(
    state=AnswerState.PARTIAL,
    answer_text=(
        "The cited passage describes the account reset path, "
        "but the device-specific step is still unknown."
    ),
    claims=[
        Claim(
            claim_id="claim-1",
            text="The account reset starts in the account portal.",
            source_ids=["doc-account-reset-v3#section-2"],
        )
    ],
    missing_information=[missing_device],
    ticket_draft=TicketDraft(
        summary="Account reset cannot be completed",
        description=(
            "The requester reached the reset path but still needs "
            "device-specific guidance."
        ),
        category="account_access",
        proposed_queue="service_desk",
        proposed_priority=None,
        source_ids=["doc-account-reset-v3#section-2"],
        missing_information=[missing_device],
    ),
)

print(result.model_dump_json(indent=2))


Verified course plan date: 2026-10-23