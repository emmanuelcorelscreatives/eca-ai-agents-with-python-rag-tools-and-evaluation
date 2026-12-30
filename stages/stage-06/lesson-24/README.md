# Lesson 24: Building a Python MCP (Model Context Protocol) Tool Server (Knowledge + Ticketing Tools)

This lab continues Stage 6. Lessons 22 and 23 built a bounded harness and safe tool contracts inside one program. Lesson 24 publishes two tools from an MCP server: `search_knowledge` and `draft_ticket`.

A direct call has no published tool list. Calling `draft_ticket` twice with summary `Printer is offline` submits `D-3001` and then `D-3002`. An unknown name, `close_ticket`, is reported as claimed success.

The MCP server publishes the tools over stdio:

1. `search_knowledge` requires `query` as text. Its annotation says it is read-only.
2. `draft_ticket` requires `summary` and `idempotency_key`, both text. Its annotation says it is not read-only and that the call is idempotent.
3. A client lists the tools before calling them.
4. Search returns `KB-01 Guest Wi-Fi` and stores no draft.
5. The first draft stores `D-3001` with `submitted` set to false.
6. The same key and the same summary replay `D-3001`.
7. A missing idempotency key and a numeric summary are errors.
8. The same key with a different summary is rejected, and drafts stored stays 1.

The lab uses MCP Python SDK 2.4.1. In that version the server class is `MCPServer`.

## Run

```bash
cd stages/stage-06/lesson-24
uv sync
uv run python -m helpdesk_mcp.demo --case naive_retry
uv run python -m helpdesk_mcp.demo --case naive_unknown
uv run python -m helpdesk_mcp.demo --case list_tools
uv run python -m helpdesk_mcp.demo --case search
uv run python -m helpdesk_mcp.demo --case draft
uv run python -m helpdesk_mcp.demo --case draft_retry
uv run python -m helpdesk_mcp.demo --case missing_key
uv run python -m helpdesk_mcp.demo --case wrong_type
uv run python -m helpdesk_mcp.demo --case key_conflict
uv run pytest -v
```

## Files

- `src/helpdesk_mcp/knowledge.py` — synthetic knowledge articles and search
- `src/helpdesk_mcp/tickets.py` — ticket drafts and idempotency store
- `src/helpdesk_mcp/naive.py` — direct calls with no protocol listing
- `src/helpdesk_mcp/server.py` — MCP server and the two tools
- `src/helpdesk_mcp/demo.py` — recorded cases over stdio
- `tests/test_mcp_server.py` — ten tests

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
