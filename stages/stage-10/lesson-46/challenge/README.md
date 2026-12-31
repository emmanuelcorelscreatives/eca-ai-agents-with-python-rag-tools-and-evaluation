# Lesson 46 Challenge: Add a `get_ticket` MCP Tool

Extend `capstone_helpdesk` so that:
1. `MCPServer` exposes a fourth tool `get_ticket(ticket_id)` in `TOOL_SPECS` and `handle_rpc`.
2. Calling `get_ticket` returns `{"found": True, "ticket": ...}` for an existing ticket ID (`TKT-1001`) and `{"found": False, "ticket": None}` otherwise.
3. Add a `pytest` test verifying `tools/list` returns 4 tools and `get_ticket` retrieves a ticket opened by `HelpDeskAgent`.
