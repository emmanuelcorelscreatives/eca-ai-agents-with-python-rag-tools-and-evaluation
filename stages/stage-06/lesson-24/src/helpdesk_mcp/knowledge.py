"""Synthetic help-desk knowledge articles searched by the MCP server."""

ARTICLES = [
    {
        "id": "KB-01",
        "title": "Guest Wi-Fi",
        "text": "The guest network is for visitors and does not reach internal systems.",
    },
    {
        "id": "KB-02",
        "title": "Printer offline",
        "text": "If the printer is offline, check the cable and restart the print queue.",
    },
    {
        "id": "KB-03",
        "title": "Loaner laptop",
        "text": "Temporary workers receive loaner laptops only after signing equipment forms.",
    },
]


def search_articles(query: str) -> list[dict]:
    needle = query.strip().lower()
    hits = []
    for article in ARTICLES:
        haystack = f"{article['title']} {article['text']}".lower()
        if needle and needle in haystack:
            hits.append(article)
    return hits
