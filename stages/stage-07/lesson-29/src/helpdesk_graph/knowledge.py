"""Offline help-desk articles. No provider is called."""

ARTICLES = {
    "printer": "The printer is offline until facilities replaces the toner.",
    "guest": "The guest network is for visitors and does not reach internal systems.",
}


def lookup_article(topic: str) -> str:
    return ARTICLES.get(topic, "not found")
