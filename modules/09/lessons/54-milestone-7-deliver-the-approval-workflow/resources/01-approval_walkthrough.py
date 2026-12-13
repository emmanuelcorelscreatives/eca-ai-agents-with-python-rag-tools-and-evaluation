AI Agents with Python: RAG, Tools and Evaluation — Lesson 54: Milestone 7: Deliver the Approval Workflow
Resource: approval_walkthrough.py
Purpose: Runnable, standard-library-only synthetic approval demonstration. It uses unittest.mock.Mock to record attempted adapter calls, without connecting to a ticket service. ([docs.python.org](https://docs.python.org/3/library/unittest.mock-examples.html?utm_source=openai))

from dataclasses import dataclass
from hashlib import sha256
import json
from unittest.mock import Mock


@dataclass(frozen=True)
class Actor:
    user_id: str
    role: str


@dataclass
class Draft:
    draft_id: str
    version: int
    requester: str
    destination: str
    subject: str
    description: str
    evidence: tuple[str, ...]
    expires_at: int
    status: str = 'PENDING'
    approved_by: str | None = None
    approval_fingerprint: str | None = None


def fingerprint(draft: Draft) -> str:
    payload = {
        'draft_id': draft.draft_id,
        'version': draft.version,
        'requester': draft.requester,
        'destination': draft.destination,
        'subject': draft.subject,
        'description': draft.description,
        'evidence': draft.evidence,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()
    return sha256(encoded).hexdigest()


def preview(draft: Draft) -> tuple[int, str]:
    print('PREVIEW', {
        'draft_id': draft.draft_id,
        'version': draft.version,
        'requester': draft.requester,
        'destination': draft.destination,
        'subject': draft.subject,
        'description': draft.description,
        'evidence': draft.evidence,
        'expires_at': draft.expires_at,
        'fingerprint': fingerprint(draft),
    })
    return draft.version, fingerprint(draft)


def matches(draft: Draft, expected_version: int,
            expected_fingerprint: str) -> bool:
    return (expected_version == draft.version
            and expected_fingerprint == fingerprint(draft))


def review(draft: Draft, actor: Actor, decision: str, now: int,
           expected_version: int, expected_fingerprint: str) -> str:
    if actor.role != 'reviewer' or actor.user_id == draft.requester:
        return 'DENIED_REVIEWER'
    if not matches(draft, expected_version, expected_fingerprint):
        return 'STALE_PREVIEW'
    if now >= draft.expires_at:
        draft.status = 'EXPIRED'
        return 'EXPIRED'
    if draft.status != 'PENDING':
        return 'DENIED_' + draft.status
    if decision == 'approve':
        draft.status = 'APPROVED'
        draft.approved_by = actor.user_id
        draft.approval_fingerprint = fingerprint(draft)
        return 'APPROVED'
    if decision == 'reject':
        draft.status = 'REJECTED'
        return 'REJECTED'
    return 'INVALID_DECISION'


def edit_subject(draft: Draft, actor: Actor, subject: str) -> str:
    if actor.user_id != draft.requester or actor.role != 'requester':
        return 'DENIED_REQUESTER'
    if draft.status not in ('PENDING', 'APPROVED'):
        return 'DENIED_' + draft.status
    draft.subject = subject
    draft.version += 1
    draft.status = 'PENDING'
    draft.approved_by = None
    draft.approval_fingerprint = None
    return 'EDITED_REVIEW_REQUIRED'


def request_action(draft: Draft, actor: Actor, now: int,
                   expected_version: int, expected_fingerprint: str,
                   adapter: Mock) -> str:
    if actor.role != 'requester' or actor.user_id != draft.requester:
        return 'DENIED_REQUESTER'
    if not matches(draft, expected_version, expected_fingerprint):
        return 'STALE_PREVIEW'
    if now >= draft.expires_at:
        draft.status = 'EXPIRED'
        return 'EXPIRED'
    if draft.status != 'APPROVED':
        return 'DENIED_' + draft.status
    if not draft.approved_by or draft.approval_fingerprint != fingerprint(draft):
        return 'DENIED_APPROVAL_MISMATCH'
    draft.status = 'CONSUMED'
    adapter.submit(draft.draft_id, draft.version, draft.destination,
                   draft.subject, draft.description, draft.evidence)
    return 'MOCKED_ACTION'


def fresh() -> Draft:
    return Draft('T-104', 1, 'alice', 'sandbox-helpdesk',
                 'VPN access', 'Cannot connect to VPN.',
                 ('DOC-7#p2',), 110)


def step(label: str, result: str, draft: Draft, adapter: Mock,
         expected_result: str, expected_calls: int) -> None:
    assert result == expected_result, (label, result, expected_result)
    assert adapter.submit.call_count == expected_calls, label
    print(label, 'result=' + result, 'status=' + draft.status,
          'version=' + str(draft.version),
          'mock_calls=' + str(adapter.submit.call_count))


def main() -> None:
    alice = Actor('alice', 'requester')
    ruth = Actor('ruth', 'reviewer')

    print('\nCASE unapproved')
    draft, adapter = fresh(), Mock()
    version, mark = preview(draft)
    step('action before review',
         request_action(draft, alice, 100, version, mark, adapter),
         draft, adapter, 'DENIED_PENDING', 0)
    step('requester self-approval',
         review(draft, alice, 'approve', 100, version, mark),
         draft, adapter, 'DENIED_REVIEWER', 0)

    print('\nCASE approve')
    draft, adapter = fresh(), Mock()
    version, mark = preview(draft)
    step('reviewer approves',
         review(draft, ruth, 'approve', 100, version, mark),
         draft, adapter, 'APPROVED', 0)
    step('reviewer repeats approval',
         review(draft, ruth, 'approve', 100, version, mark),
         draft, adapter, 'DENIED_APPROVED', 0)
    step('first action',
         request_action(draft, alice, 100, version, mark, adapter),
         draft, adapter, 'MOCKED_ACTION', 1)
    step('repeated action',
         request_action(draft, alice, 100, version, mark, adapter),
         draft, adapter, 'DENIED_CONSUMED', 1)
    adapter.submit.assert_called_once_with(
        'T-104', 1, 'sandbox-helpdesk', 'VPN access',
        'Cannot connect to VPN.', ('DOC-7#p2',))

    print('\nCASE reject')
    draft, adapter = fresh(), Mock()
    version, mark = preview(draft)
    step('reviewer rejects',
         review(draft, ruth, 'reject', 100, version, mark),
         draft, adapter, 'REJECTED', 0)
    step('action after rejection',
         request_action(draft, alice, 100, version, mark, adapter),
         draft, adapter, 'DENIED_REJECTED', 0)
    step('approval after rejection',
         review(draft, ruth, 'approve', 100, version, mark),
         draft, adapter, 'DENIED_REJECTED', 0)
    adapter.submit.assert_not_called()

    print('\nCASE edit')
    draft, adapter = fresh(), Mock()
    old_version, old_mark = preview(draft)
    step('approve old version',
         review(draft, ruth, 'approve', 100, old_version, old_mark),
         draft, adapter, 'APPROVED', 0)
    step('requester changes subject',
         edit_subject(draft, alice, 'Laptop VPN connection fails'),
         draft, adapter, 'EDITED_REVIEW_REQUIRED', 0)
    step('action with old preview',
         request_action(draft, alice, 101, old_version, old_mark, adapter),
         draft, adapter, 'STALE_PREVIEW', 0)
    version, mark = preview(draft)
    step('approve new version',
         review(draft, ruth, 'approve', 101, version, mark),
         draft, adapter, 'APPROVED', 0)
    step('action with new approval',
         request_action(draft, alice, 101, version, mark, adapter),
         draft, adapter, 'MOCKED_ACTION', 1)
    adapter.submit.assert_called_once_with(
        'T-104', 2, 'sandbox-helpdesk', 'Laptop VPN connection fails',
        'Cannot connect to VPN.', ('DOC-7#p2',))

    print('\nCASE expiry')
    draft, adapter = fresh(), Mock()
    version, mark = preview(draft)
    step('review at expiry',
         review(draft, ruth, 'approve', 110, version, mark),
         draft, adapter, 'EXPIRED', 0)
    adapter.submit.assert_not_called()
    draft, adapter = fresh(), Mock()
    version, mark = preview(draft)
    step('review before expiry',
         review(draft, ruth, 'approve', 100, version, mark),
         draft, adapter, 'APPROVED', 0)
    step('action at expiry',
         request_action(draft, alice, 110, version, mark, adapter),
         draft, adapter, 'EXPIRED', 0)
    adapter.submit.assert_not_called()


if __name__ == '__main__':
    main()


Verified course plan date: 2026-10-23