AI Agents with Python: RAG, Tools and Evaluation — Lesson 69: Test the Approval State Machine
Resource: tests/test_approval_state.py
Purpose: Runnable pytest assertions for edited, rejected, expired, repeated, and unauthorized approval decisions.

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import pytest

from approval_state import Actor, ApprovalWorkflow, DecisionDenied, Draft


@dataclass
class FakeClock:
    current: datetime

    def __call__(self) -> datetime:
        return self.current


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock(datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc))


@pytest.fixture
def workflow(clock: FakeClock) -> ApprovalWorkflow:
    draft = Draft(
        draft_id='draft-1',
        requester_id='requester-1',
        reviewer_id='reviewer-1',
        version=1,
        title='Cannot sign in',
        description='Employee reports a sign-in problem.',
        destination='Sandbox help desk',
        status='pending',
        expires_at=clock.current + timedelta(minutes=5),
    )
    return ApprovalWorkflow(draft, clock)


@pytest.fixture
def reviewer() -> Actor:
    return Actor(user_id='reviewer-1', role='reviewer')


def test_edit_requires_new_approval(workflow: ApprovalWorkflow, reviewer: Actor) -> None:
    original = workflow.snapshot()
    workflow.decide(actor=reviewer, action='approve', request_id='req-1')
    assert workflow.is_approved(original)

    workflow.edit(
        title='Reset locked account',
        description='Employee reports a sign-in problem.',
        destination='Sandbox help desk',
    )
    changed = workflow.snapshot()
    assert workflow.draft.version == 2
    assert workflow.draft.status == 'pending'
    assert not workflow.is_approved(original)
    assert not workflow.is_approved(changed)

    with pytest.raises(DecisionDenied) as error:
        workflow.decide(actor=reviewer, action='approve', request_id='req-1')
    assert error.value.code == 'DUPLICATE_REQUEST'
    assert len(workflow.decisions) == 1
    assert not workflow.is_approved(changed)

    workflow.decide(actor=reviewer, action='approve', request_id='req-2')
    assert workflow.is_approved(changed)
    assert not workflow.is_approved(original)
    assert len(workflow.decisions) == 2


def test_rejection_is_final_for_this_version(
    workflow: ApprovalWorkflow, reviewer: Actor
) -> None:
    snapshot = workflow.snapshot()
    workflow.decide(actor=reviewer, action='reject', request_id='req-1')
    assert workflow.draft.status == 'rejected'
    assert not workflow.is_approved(snapshot)
    assert len(workflow.decisions) == 1

    with pytest.raises(DecisionDenied) as error:
        workflow.decide(actor=reviewer, action='approve', request_id='req-2')
    assert error.value.code == 'NOT_PENDING'
    assert workflow.draft.status == 'rejected'
    assert len(workflow.decisions) == 1


def test_expiry_at_boundary(
    workflow: ApprovalWorkflow, clock: FakeClock, reviewer: Actor
) -> None:
    snapshot = workflow.snapshot()
    clock.current = workflow.draft.expires_at

    with pytest.raises(DecisionDenied) as error:
        workflow.decide(actor=reviewer, action='approve', request_id='req-1')
    assert error.value.code == 'EXPIRED'
    assert workflow.draft.status == 'expired'
    assert not workflow.is_approved(snapshot)
    assert workflow.decisions == []


def test_duplicate_and_later_decision_requests(
    workflow: ApprovalWorkflow, reviewer: Actor
) -> None:
    snapshot = workflow.snapshot()
    workflow.decide(actor=reviewer, action='approve', request_id='req-1')

    with pytest.raises(DecisionDenied) as duplicate:
        workflow.decide(actor=reviewer, action='approve', request_id='req-1')
    assert duplicate.value.code == 'DUPLICATE_REQUEST'

    with pytest.raises(DecisionDenied) as later:
        workflow.decide(actor=reviewer, action='approve', request_id='req-2')
    assert later.value.code == 'NOT_PENDING'
    assert workflow.is_approved(snapshot)
    assert workflow.draft.version == 1
    assert len(workflow.decisions) == 1


@pytest.mark.parametrize(
    'actor',
    [
        Actor(user_id='reviewer-outsider', role='reviewer'),
        Actor(user_id='requester-1', role='requester'),
    ],
    ids=['unassigned-reviewer', 'requester'],
)
def test_unauthorized_reviewer_leaves_draft_untouched(
    workflow: ApprovalWorkflow, actor: Actor
) -> None:
    before = workflow.draft
    with pytest.raises(DecisionDenied) as error:
        workflow.decide(actor=actor, action='approve', request_id='req-1')
    assert error.value.code == 'UNAUTHORIZED'
    assert workflow.draft == before
    assert workflow.draft.status == 'pending'
    assert workflow.decisions == []


Verified course plan date: 2026-10-23