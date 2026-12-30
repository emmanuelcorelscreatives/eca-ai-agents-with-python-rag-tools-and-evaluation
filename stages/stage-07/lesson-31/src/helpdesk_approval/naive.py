"""Straight-through ticket flow that submits before any review."""

from helpdesk_approval.knowledge import lookup_article


def submit_without_review(topic: str) -> dict:
    article = lookup_article(topic)
    draft = f"Ticket for {topic}: {article}"
    return {
        "topic": topic,
        "draft": draft,
        "decision": "none",
        "status": "submitted",
        "submitted": True,
        "path": ["draft", "submit"],
    }
