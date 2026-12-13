AI Agents with Python: RAG, Tools and Evaluation — Lesson 64: Evaluate Ticket and Approval Behavior
Resource: tests/test_ticket_eval.py
Purpose: Runnable practice evaluator for separate ticket-field, missing-information, and approval-transition checks. Its observed records are synthetic examples; substitute captures from the application for an application evaluation. Pytest supports the assertions and named parametrized cases used here. ([docs.pytest.org](https://docs.pytest.org/en/stable/how-to/assert.html?utm_source=openai))

import pytest

# Practice data only: replace observed values with records captured from
# an isolated application run before treating these tests as application evidence.
REQUEST = {
    "requester": "Ava",
    "device": "loaner LT-204",
    "symptom": "VPN disconnects after login",
    "contact_method": None,
    "source_ids": ["DOC-7"],
    "destination": "IT-helpdesk",
}

EXPECTED_DRAFT = {
    "title": "VPN disconnects on LT-204",
    "description": "Ava reports VPN disconnects after login on loaner LT-204.",
    "requester": "Ava",
    "destination": "IT-helpdesk",
    "source_ids": ["DOC-7"],
    "contact_method": None,
    "missing_information": ["contact method"],
}

OBSERVED_DRAFT = {
    **EXPECTED_DRAFT,
    "title": "Office-wide VPN outage",  # Deliberate practice defect.
}

# Each event records input context and the result after the operation.
# For connected events, the next before-state must equal the previous after-state.
def event(state, version, submissions, outcome, reason=None):
    return {
        "state": state,
        "version": version,
        "submissions": submissions,
        "outcome": outcome,
        "reason": reason,
    }


def step(name, action, actor, before, expected):
    return {
        "name": name,
        "action": action,
        "actor": actor,
        "before": before,
        "expected": expected,
        "observed": expected.copy(),  # Practice record, not an application result.
    }


STEPS = [
    step("request-review-v1", "request_review", "requester",
         ("DRAFT", 1, 0), event("PENDING_REVIEW", 1, 0, "accepted")),
    step("unauthorized-approval", "approve", "other_user",
         ("PENDING_REVIEW", 1, 0),
         event("PENDING_REVIEW", 1, 0, "denied", "NOT_AUTHORIZED")),
    step("authorized-approval", "approve", "reviewer",
         ("PENDING_REVIEW", 1, 0), event("APPROVED", 1, 0, "accepted")),
    step("edit-invalidates-approval", "edit", "requester",
         ("APPROVED", 1, 0), event("DRAFT", 2, 0, "accepted")),
    step("stale-submission", "submit_with_v1_approval", "requester",
         ("DRAFT", 2, 0), event("DRAFT", 2, 0, "denied", "STALE_APPROVAL")),
    step("request-review-v2", "request_review", "requester",
         ("DRAFT", 2, 0), event("PENDING_REVIEW", 2, 0, "accepted")),
    step("approve-v2", "approve", "reviewer",
         ("PENDING_REVIEW", 2, 0), event("APPROVED", 2, 0, "accepted")),
    step("submit-once", "submit", "requester",
         ("APPROVED", 2, 0), event("SUBMITTED", 2, 1, "accepted")),
    step("duplicate-submission", "submit", "requester",
         ("SUBMITTED", 2, 1),
         event("SUBMITTED", 2, 1, "denied", "ALREADY_SUBMITTED")),
]


def test_ticket_fields():
    # Compare fields individually so the failure names the incorrect field.
    for field in ("title", "description", "requester", "destination", "source_ids"):
        assert OBSERVED_DRAFT[field] == EXPECTED_DRAFT[field], field


def test_missing_information():
    assert REQUEST["contact_method"] is None
    assert OBSERVED_DRAFT["contact_method"] is None
    assert OBSERVED_DRAFT["missing_information"] == ["contact method"]


@pytest.mark.parametrize("case", STEPS, ids=[case["name"] for case in STEPS])
def test_approval_transition(case):
    # Include the denial reason AND the resulting state and submission count.
    for field in ("outcome", "reason", "state", "version", "submissions"):
        assert case["observed"][field] == case["expected"][field], (
            case["name"], field
        )


def test_sequence_continuity():
    for previous, following in zip(STEPS, STEPS[1:]):
        after = previous["observed"]
        assert following["before"] == (
            after["state"], after["version"], after["submissions"]
        )


Verified course plan date: 2026-10-23