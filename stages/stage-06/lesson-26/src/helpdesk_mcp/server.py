"""MCP tool server from Lesson 24, plus knowledge and policy resources."""

from typing import Annotated

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

from helpdesk_mcp.knowledge import ARTICLES, search_articles
from helpdesk_mcp.tickets import draft_ticket

mcp = MCPServer(
    "helpdesk-tools",
    instructions="Search help-desk knowledge, draft tickets, and read published resources.",
)


@mcp.tool(
    name="search_knowledge",
    description="Search help-desk knowledge articles. This tool only reads.",
    annotations=ToolAnnotations(read_only_hint=True, idempotent_hint=True),
)
def search_knowledge(
    query: Annotated[str, Field(min_length=1, description="Words to find in the knowledge articles")],
) -> str:
    hits = search_articles(query)
    if not hits:
        return f"No knowledge article matched query {query}."
    return " | ".join(f"{hit['id']} {hit['title']}: {hit['text']}" for hit in hits)


@mcp.tool(
    name="draft_ticket",
    description="Draft a help-desk ticket. The draft is stored and is not submitted.",
    annotations=ToolAnnotations(read_only_hint=False, idempotent_hint=True),
)
def draft_ticket_tool(
    summary: Annotated[str, Field(min_length=1, description="Short description of the problem")],
    idempotency_key: Annotated[str, Field(min_length=1, description="Key that identifies one intended draft")],
) -> str:
    result = draft_ticket(summary, idempotency_key)
    return f"{result['status']}: {result['message']} | drafts stored: {result['drafts']}"


@mcp.resource(
    "helpdesk://knowledge/catalog",
    name="knowledge_catalog",
    description="Titles of the published help-desk knowledge articles.",
    mime_type="text/plain",
)
def knowledge_catalog() -> str:
    return " | ".join(f"{article['id']} {article['title']}" for article in ARTICLES)


@mcp.resource(
    "helpdesk://policy/drafts",
    name="draft_policy",
    description="Policy that a drafted ticket is not submitted.",
    mime_type="text/plain",
)
def draft_policy() -> str:
    return "A drafted ticket is stored and is not submitted."


@mcp.resource(
    "helpdesk://knowledge/{article_id}",
    name="knowledge_article",
    description="One help-desk knowledge article, selected by article id.",
    mime_type="text/plain",
)
def knowledge_article(article_id: str) -> str:
    for article in ARTICLES:
        if article["id"].lower() == article_id.lower():
            return f"{article['id']} {article['title']}: {article['text']}"
    return f"No knowledge article matched id {article_id}."


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
