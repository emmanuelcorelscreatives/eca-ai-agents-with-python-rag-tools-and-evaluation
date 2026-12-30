"""Straight-line help-desk flow. Every topic takes the answer step."""

from helpdesk_graph.knowledge import lookup_article


def naive_flow(topic: str) -> dict:
    article = lookup_article(topic)
    return {
        "topic": topic,
        "article": article,
        "route": "answer",
        "answer": f"answered: {article}",
        "path": ["lookup", "answer"],
    }
