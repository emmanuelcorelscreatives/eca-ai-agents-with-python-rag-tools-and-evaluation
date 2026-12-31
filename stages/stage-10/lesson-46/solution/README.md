# Lesson 46 Challenge Solution Outline

1. Append a `get_ticket` schema entry to `TOOL_SPECS` in `src/capstone_helpdesk/mcp_server.py`.
2. In `MCPServer.handle_rpc`, add an `if name == "get_ticket":` branch that searches `self.tickets` by `ticket_id`.
3. In `tests/test_capstone_helpdesk.py`, call `/helpdesk/ask` to create `TKT-1001`, then call `/mcp` with `get_ticket` and assert `found is True`.
