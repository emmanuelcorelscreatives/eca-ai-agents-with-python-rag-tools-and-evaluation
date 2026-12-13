AI Agents with Python: RAG, Tools and Evaluation — Lesson 70: Simulate External Failures
Resource: tests/test_external_failures.py
Purpose: Reproducible mock tests for model, embedding, and ticket-adapter failures.

from copy import deepcopy
from unittest.mock import Mock

import pytest

from app.failures import (
    Draft,
    EmbeddingError,
    TicketAdapterError,
    answer,
    retrieve,
    submit_ticket,
)


def test_model_timeout():
    model = Mock(side_effect=TimeoutError("simulated model timeout"))

    result = answer("Where is the guide?", model)

    assert result.state == "retry_later"
    assert "simulated model timeout" not in result.message
    model.assert_called_once_with("Where is the guide?", timeout=3)


def test_embedding_error_stops_retrieval():
    embed = Mock(side_effect=EmbeddingError("simulated embedding error"))
    index = Mock()

    result = retrieve("Where is the guide?", embed, index)

    assert result.state == "retrieval_unavailable"
    embed.assert_called_once_with("Where is the guide?")
    index.assert_not_called()


@pytest.mark.parametrize(
    "failure",
    [TicketAdapterError("simulated adapter error"),
     TimeoutError("simulated ticket timeout")],
)
def test_ticket_failure_preserves_draft(failure):
    draft = Draft(
        id="d-17",
        version=2,
        status="approved",
        payload={"summary": "Cannot sign in"},
    )
    before = deepcopy(draft.payload)
    drafts = {draft.id: draft}
    adapter = Mock()
    adapter.submit.side_effect = failure

    result = submit_ticket("d-17", drafts, adapter)

    assert result.state == "submission_unknown"
    assert result.draft_version == 2
    assert draft.payload == before
    assert draft.version == 2
    assert draft.status == "submission_unknown"
    adapter.submit.assert_called_once_with(
        before, idempotency_key="d-17:2"
    )

    second = submit_ticket("d-17", drafts, adapter)

    assert second.state == "not_submittable"
    assert adapter.submit.call_count == 1


Verified course plan date: 2026-10-23