# Lesson 25: Consuming MCP Tools & Resource Discovery from a Python Client

This lesson continues Stage 6. Lesson 24 published a Python MCP tool server. Lesson 25 adds a Python client that discovers tools and resources before it calls or reads anything.

A naive client guesses the tool `lookup_article` and the resource `helpdesk://articles`. Neither name was published.

The discovering client:

1. Lists tools and keeps the names the server returned.
2. Lists static resources and resource templates.
3. Reads a published URI, or fills the article template.
4. Calls a tool only when its name is in the discovered list.
5. Refuses `lookup_article`, and calls sent stays 0.

`KB-99` matches the template, so the status is ok and the result says no knowledge article matched. `helpdesk://articles` is an unknown resource error.

## Run

```bash
cd stages/stage-06/lesson-25
uv sync
uv run python -m helpdesk_mcp.client --case naive_guess
uv run python -m helpdesk_mcp.client --case discover_tools
uv run python -m helpdesk_mcp.client --case discover_resources
uv run python -m helpdesk_mcp.client --case read_catalog
uv run python -m helpdesk_mcp.client --case read_article
uv run python -m helpdesk_mcp.client --case read_missing
uv run python -m helpdesk_mcp.client --case read_unknown
uv run python -m helpdesk_mcp.client --case call_search
uv run python -m helpdesk_mcp.client --case refuse_unknown
uv run pytest -v
```

## Files

- `src/helpdesk_mcp/server.py` — Lesson 24 tools plus knowledge and policy resources
- `src/helpdesk_mcp/client.py` — discovery, resource reads, and guarded tool calls
- `src/helpdesk_mcp/naive_client.py` — guessed tool and resource names
- `tests/test_mcp_client.py` — ten tests

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
