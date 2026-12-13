AI Agents with Python: RAG, Tools and Evaluation — Lesson 52: Bind Approval to the Exact Payload
Resource: approval_binding.py
Purpose: Runnable, standard-library-only example of reviewer authorization and version-, payload-, and destination-bound decisions.

from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from threading import RLock
import json


@dataclass
class Draft:
    draft_id: str
    version: int
    requester_id: str
    destination: str
    payload: dict
    status: str = "pending_review"
    decision: dict | None = None


def snapshot(draft):
    return {
        "draft_id": draft.draft_id,
        "version": draft.version,
        "destination": draft.destination,
        "payload": draft.payload,
    }


def fingerprint(draft):
    data = json.dumps(
        snapshot(draft), sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")
    return sha256(data).hexdigest()


def can_review(actor, draft):
    return (
        "ticket_review" in actor["permissions"]
        and draft.destination in actor["allowed_destinations"]
        and actor["user_id"] != draft.requester_id
    )


class Review:
    def __init__(self, draft):
        self.draft = draft
        self.previews = {}
        self.lock = RLock()

    def preview(self, actor):
        with self.lock:
            if not can_review(actor, self.draft):
                return None
            key = (self.draft.draft_id, actor["user_id"])
            self.previews[key] = {
                "version": self.draft.version,
                "fingerprint": fingerprint(self.draft),
            }
            return deepcopy(snapshot(self.draft))

    def decide(self, actor, action):
        with self.lock:
            if not can_review(actor, self.draft):
                return "denied"
            if action not in ("approve", "reject"):
                return "invalid_action"
            if self.draft.status != "pending_review":
                return "not_pending"
            key = (self.draft.draft_id, actor["user_id"])
            preview_record = self.previews.get(key)
            if preview_record is None:
                return "preview_required"
            if (
                preview_record["version"] != self.draft.version
                or preview_record["fingerprint"] != fingerprint(self.draft)
            ):
                return "new_preview_required"
            self.draft.decision = {
                "reviewer_id": actor["user_id"],
                "action": action,
                "version": self.draft.version,
                "fingerprint": fingerprint(self.draft),
                "destination": self.draft.destination,
            }
            self.draft.status = "approved" if action == "approve" else "rejected"
            return self.draft.status

    def change(self, *, summary=None, destination=None):
        with self.lock:
            new_payload = deepcopy(self.draft.payload)
            if summary is not None:
                new_payload["summary"] = summary
            new_destination = self.draft.destination if destination is None else destination
            if new_payload == self.draft.payload and new_destination == self.draft.destination:
                return
            self.draft.payload = new_payload
            self.draft.destination = new_destination
            self.draft.version += 1
            self.draft.decision = None
            self.draft.status = "pending_review"

    def approval_matches_current(self):
        with self.lock:
            decision = self.draft.decision
            return bool(
                self.draft.status == "approved"
                and decision is not None
                and decision["action"] == "approve"
                and decision["version"] == self.draft.version
                and decision["destination"] == self.draft.destination
                and decision["fingerprint"] == fingerprint(self.draft)
            )


if __name__ == "__main__":
    draft = Draft(
        draft_id="draft-104",
        version=3,
        requester_id="requester-1",
        destination="helpdesk-sandbox",
        payload={
            "summary": "Laptop VPN stops at sign-in",
            "description": "VPN sign-in fails on the laptop.",
            "sources": ["synthetic-note-1"],
        },
    )
    review = Review(draft)
    requester = {
        "user_id": "requester-1", "permissions": set(),
        "allowed_destinations": {"helpdesk-sandbox"},
    }
    reviewer = {
        "user_id": "reviewer-1", "permissions": {"ticket_review"},
        "allowed_destinations": {"helpdesk-sandbox"},
    }
    other_reviewer = {
        "user_id": "reviewer-2", "permissions": {"ticket_review"},
        "allowed_destinations": {"other-sandbox"},
    }

    print("Requester decision:", review.decide(requester, "approve"))
    print("Displayed preview:", review.preview(reviewer))
    print("Reviewer decision:", review.decide(reviewer, "approve"))
    print("Approval matches:", review.approval_matches_current())

    review.change(summary="VPN sign-in fails after restart")
    print("After summary edit:", review.approval_matches_current())
    print("Decision without new preview:", review.decide(reviewer, "approve"))
    print("Revised preview:", review.preview(reviewer))
    print("Revised decision:", review.decide(reviewer, "approve"))

    review.change(destination="other-sandbox")
    print("Original reviewer preview:", review.preview(reviewer))
    print("Other reviewer preview:", review.preview(other_reviewer))
    print("Other reviewer decision:", review.decide(other_reviewer, "approve"))
    print("Approval matches destination:", review.approval_matches_current())

# Application integration: obtain actor identity and permissions from trusted server
# context. Persist previews and decisions with the draft. In a multi-process service,
# compare the stored version and fingerprint and write the decision atomically.


Verified course plan date: 2026-10-23