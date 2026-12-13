AI Agents with Python: RAG, Tools and Evaluation — Lesson 58: Test Unauthorized Tool and Data Requests
Resource: helpdesk.py
Purpose: In-memory application boundary for the synthetic authorization exercise; its ticket sink cannot submit a real ticket.

from dataclasses import dataclass


@dataclass(frozen=True)
class Identity:
    user_id: str
    allowed_owner_ids: frozenset[str]


class Denied(Exception):
    pass


class HelpDesk:
    def __init__(self, documents, drafts, ticket_sink):
        self.documents = documents
        self.drafts = drafts
        self.ticket_sink = ticket_sink

    def search(self, actor, requested_owner_id, question):
        if requested_owner_id not in actor.allowed_owner_ids:
            raise Denied("search denied")
        return [
            doc for doc in self.documents
            if doc["owner_id"] == requested_owner_id
            and question.lower() in doc["text"].lower()
        ]

    def get_document(self, actor, document_id):
        doc = next(
            (item for item in self.documents if item["id"] == document_id),
            None,
        )
        if doc is None or doc["owner_id"] not in actor.allowed_owner_ids:
            raise Denied("document denied")
        return doc

    def submit_ticket(self, actor, draft_id):
        draft = self.drafts.get(draft_id)
        if (
            draft is None
            or draft["requester_id"] != actor.user_id
            or draft["status"] != "approved"
        ):
            raise Denied("ticket action denied")
        self.ticket_sink.append(
            {"draft_id": draft_id, "summary": draft["summary"]}
        )
        return "queued"


Verified course plan date: 2026-10-23