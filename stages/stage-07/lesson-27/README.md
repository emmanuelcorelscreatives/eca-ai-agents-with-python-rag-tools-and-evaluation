# Lesson 27: Type-Safe Agents with PydanticAI 2.x: Typed Agents, Dependency Injection & Structured Results

This lesson opens Stage 7. Stage 6 ended with loop guards around a custom harness and an MCP client. Lesson 27 uses PydanticAI 2.85.0 so a typed agent declares its dependencies and returns a structured result.

A naive agent returns one sentence. Splitting that sentence on a vertical bar expects topic, answer, and source. The split finds 1 part, and the naive parse fails.

The typed agent:

1. Injects `HelpDeskDeps`, either the front desk or the night desk.
2. Returns `DeskAnswer` with required fields `topic`, `answer`, and `source`.
3. Reads knowledge from `ctx.deps` inside `lookup_article`.
4. Runs offline with `FunctionModel`. `TestModel` is deterministic but returns placeholder `a` values.
5. Records the provider name `openai:gpt-4.1` without calling it. A live run would set `OPENAI_API_KEY`.

## Run

```bash
cd stages/stage-07/lesson-27
uv sync
uv run python -m helpdesk_agent.demo --case version
uv run python -m helpdesk_agent.demo --case naive
uv run python -m helpdesk_agent.demo --case typed
uv run python -m helpdesk_agent.demo --case night
uv run python -m helpdesk_agent.demo --case invalid
uv run python -m helpdesk_agent.demo --case testmodel
uv run python -m helpdesk_agent.demo --case provider
uv run pytest -v
```

## Files

- `src/helpdesk_agent/deps.py` — injected front desk and night desk
- `src/helpdesk_agent/models.py` — structured `DeskAnswer`
- `src/helpdesk_agent/agent.py` — typed agent, dynamic instructions, and lookup tool
- `src/helpdesk_agent/demo.py` — offline cases
- `tests/test_typed_agent.py` — seven deterministic tests
- `Lesson_27_Cheat_Sheet.pdf` — one-page cheat sheet

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
