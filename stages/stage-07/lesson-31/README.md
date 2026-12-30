# Lesson 31: Human-in-the-Loop interrupt() Ticket Approval Queue: Drafting, Reviewing & Executing Support Tickets Safely

This is the fifth lesson of Stage 7. Lesson 30 saved each graph step to SQLite and resumed the same thread after a crash. That checkpoint kept progress, but it did not ask a person before a write. Lesson 31 pauses the graph with `interrupt()`, keeps the pending ticket in SQLite, and resumes with `Command(resume=...)` when a reviewer approves or rejects.

The straight-through flow submits the printer ticket before any review. The naive decision is `none`, the naive status is `submitted`, the naive submitted flag is `True`, and the naive path is `draft`, then `submit`.

The approval queue:

1. Drafts the ticket and sets status `drafted` and `submitted` to `False`.
2. Calls `interrupt()` in the review node with the question `Approve this support ticket?`.
3. Compiles the graph with `SqliteSaver`, because `interrupt()` needs a checkpointer.
4. Reopens `out/approvals.sqlite` and finds the pending ticket on thread `ticket-approve`.
5. Resumes with `Command(resume="approve")` or `Command(resume="reject")`.

Approve sets status `submitted` and path `draft`, `review`, then `execute`. Reject sets status `rejected`, keeps `submitted` false, and uses path `draft`, `review`, then `reject`.

The lab keeps `langgraph==1.3.6` and `langgraph-checkpoint-sqlite==3.2.0`.

## Run

```bash
cd stages/stage-07/lesson-31
uv sync
uv run python -m helpdesk_approval.demo --case version
uv run python -m helpdesk_approval.demo --case naive
uv run python -m helpdesk_approval.demo --case pause
uv run python -m helpdesk_approval.demo --case pending
uv run python -m helpdesk_approval.demo --case approve
uv run python -m helpdesk_approval.demo --case reject
uv run pytest -v
```

## Files

- `src/helpdesk_approval/knowledge.py` — offline printer and guest articles
- `src/helpdesk_approval/naive.py` — straight-through flow that submits before review
- `src/helpdesk_approval/graph.py` — draft, interrupt review, execute, and reject
- `src/helpdesk_approval/demo.py` — version, naive, pause, pending, approve, and reject cases
- `tests/test_approval.py` — five deterministic offline tests
- `Lesson_31_Cheat_Sheet.pdf` — one-page cheat sheet

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
