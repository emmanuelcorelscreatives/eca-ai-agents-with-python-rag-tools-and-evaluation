# Lesson 28: PydanticAI Deferred Tool Approvals: Holding Write Actions for Review

This is the second lesson of Stage 7. Lesson 27 built a typed PydanticAI agent with injected dependencies and structured results. A typed result checks the shape of an answer. It does not stop a write tool from running. Lesson 28 holds a write action until a reviewer approves or denies it.

A naive agent drafts a ticket as soon as the model asks. The naive output is `Ticket drafted without review.`, writes is 1, and the write log holds `Printer offline`.

The deferred flow:

1. Lets `lookup_article` run immediately, because a read does not require approval.
2. Marks `draft_ticket` with `@agent.tool_plain(requires_approval=True)`.
3. Sets `output_type=[str, DeferredToolRequests]`, so a held write ends the run as `DeferredToolRequests`.
4. Answers the held tool call id with `ToolApproved` or `ToolDenied` inside `DeferredToolResults`.
5. Resumes with `message_history` and `deferred_tool_results`. Approval executes the write. Denial returns the denial message and does not execute it.

The lab stays offline. `FunctionModel` scripts the lookup, the draft proposal, and the finish. `TestModel` is also offline: it proposes `draft_ticket` with the placeholder title `a`, and that write is still held. The provider name `openai:gpt-4.1` is recorded and is not called. A live run would set `OPENAI_API_KEY`.

## Run

```bash
cd stages/stage-07/lesson-28
uv sync
uv run python -m helpdesk_agent.demo --case version
uv run python -m helpdesk_agent.demo --case naive
uv run python -m helpdesk_agent.demo --case hold
uv run python -m helpdesk_agent.demo --case approve
uv run python -m helpdesk_agent.demo --case deny
uv run python -m helpdesk_agent.demo --case provider
uv run pytest -v
```

## Files

- `src/helpdesk_agent/naive.py` — draft ticket runs immediately
- `src/helpdesk_agent/store.py` — in-memory write log
- `src/helpdesk_agent/agent.py` — read tool, and draft ticket held for approval
- `src/helpdesk_agent/demo.py` — naive, hold, approve, deny, and provider cases
- `tests/test_deferred_approvals.py` — five deterministic offline tests
- `Lesson_28_Cheat_Sheet.pdf` — one-page cheat sheet

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
