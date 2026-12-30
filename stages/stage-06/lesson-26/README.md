# Lesson 26: Loop Guards, Max-Step Budgets, Context Compaction & Preventing Infinite Tool-Call Spirals

This lesson closes Stage 6. Lessons 22 through 25 built a bounded harness, safe tool contracts, an MCP tool server, and a discovering MCP client. Lesson 26 adds a step budget, repeated-call detection, and context compaction.

A naive loop repeats `search_knowledge` with query `guest`. It has no step budget. The demo stops only after 6 repeats, and the context grows from 172 characters to 632 characters.

The guarded loop:

1. Lists tools from the Lesson 25 server before calling.
2. Stops after 3 guarded steps if the model has not returned a final answer.
3. Blocks a tool call whose name and arguments were already used, including a repeat that is not the previous call.
4. Compacts older observations into a count, while keeping the goal and the latest observation.

## Run

```bash
cd stages/stage-06/lesson-26
uv sync
uv run python -m helpdesk_mcp.demo --case naive_spiral
uv run python -m helpdesk_mcp.demo --case budget
uv run python -m helpdesk_mcp.demo --case repeat
uv run python -m helpdesk_mcp.demo --case cycle
uv run python -m helpdesk_mcp.demo --case compact
uv run python -m helpdesk_mcp.demo --case healthy
uv run pytest -v
```

## Files

- `src/helpdesk_mcp/server.py` — Lesson 25 MCP server
- `src/helpdesk_mcp/model.py` — scripted proposals
- `src/helpdesk_mcp/loop.py` — step budget, repeated-call detection, and context compaction
- `src/helpdesk_mcp/demo.py` — command-line cases
- `tests/test_loop_guards.py` — nine tests
- `challenge/` — Stage 6 mini-challenge
- `solution/` — Stage 6 mini-challenge solution

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
