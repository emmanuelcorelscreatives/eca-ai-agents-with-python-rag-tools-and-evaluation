AI Agents with Python: RAG, Tools and Evaluation — Lesson 69: Test the Approval State Machine
Resource: approval_state.py
Purpose: Small, isolated approval workflow used by the executable test example.

from dataclasses import dataclass, replace
from datetime import datetime
from typing import Callable


class DecisionDenied(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class Actor:
    user_id: str
    role: str


Snapshot = tuple[int, str, str, str]


@dataclass(frozen=True)
class Draft:
    draft_id: str
    requester_id: str
    reviewer_id: str
    version: int
    title: str
    description: str
    destination: str
    status: str
    expires_at: datetime
    approved_snapshot: Snapshot | None = None


class ApprovalWorkflow:
    def __init__(self, draft: Draft, clock: Callable[[], datetime]):
        self.draft = draft
        self.clock = clock
        self.decisions: list[tuple[str, str, int]] = []

    def snapshot(self) -> Snapshot:
        d = self.draft
        return (d.version, d.title, d.description, d.destination)

    def is_approved(self, snapshot: Snapshot) -> bool:
        return (
            self.draft.status == 'approved'
            and self.draft.approved_snapshot == self.snapshot()
            and self.draft.approved_snapshot == snapshot
        )

    def edit(self, *, title: str, description: str, destination: str) -> None:
        if self.draft.status not in {'pending', 'approved'}:
            raise DecisionDenied('NOT_EDITABLE')
        self.draft = replace(
            self.draft,
            version=self.draft.version + 1,
            title=title,
            description=description,
            destination=destination,
            status='pending',
            approved_snapshot=None,
        )

    def decide(self, *, actor: Actor, action: str, request_id: str) -> None:
        if actor.role != 'reviewer' or actor.user_id != self.draft.reviewer_id:
            raise DecisionDenied('UNAUTHORIZED')
        if any(existing_id == request_id for existing_id, _, _ in self.decisions):
            raise DecisionDenied('DUPLICATE_REQUEST')
        if self.draft.status != 'pending':
            raise DecisionDenied('NOT_PENDING')
        if self.clock() >= self.draft.expires_at:
            self.draft = replace(self.draft, status='expired')
            raise DecisionDenied('EXPIRED')
        if action not in {'approve', 'reject'}:
            raise DecisionDenied('INVALID_DECISION')

        if action == 'approve':
            self.draft = replace(
                self.draft,
                status='approved',
                approved_snapshot=self.snapshot(),
            )
        else:
            self.draft = replace(self.draft, status='rejected')
        self.decisions.append((request_id, action, self.draft.version))


Verified course plan date: 2026-10-23