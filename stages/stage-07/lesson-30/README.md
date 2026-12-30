# Lesson 30: LangGraph SQLite/PostgreSQL Checkpointing & Crash Recovery

This is the fourth lesson of Stage 7. Lesson 29 built a directed state graph for the help-desk flow and kept state in memory for one invoke. If the process stopped, the next invoke started over. Lesson 30 saves each step to SQLite and resumes the same thread after a simulated crash.

Without a checkpointer, the memory crash says `simulated crash after lookup`, the memory checkpoint says `No checkpointer set`, and the memory result says `crash left no saved thread`.

The durable checkpoint:

1. Compiles the same help-desk graph with a checkpointer.
2. Saves progress under the thread id `ticket-printer`.
3. Raises `simulated crash after lookup` when `HELPDESK_CRASH=1`, after lookup has finished.
4. Reopens `out/checkpoints.sqlite` and reads the saved thread. The next node is `answer`, and the path is `lookup`.
5. Resumes with `invoke(None, config)` on that thread, with the crash flag off, and continues at answer without repeating lookup.

The resumed path is `lookup`, then `answer`. History has 4 checkpoints. Another thread, `ticket-other`, stays empty.

Production can swap `SqliteSaver` for `PostgresSaver`. Both implement the same checkpointer interface. Replace `SqliteSaver.from_conn_string` with `PostgresSaver.from_conn_string`, call `saver.setup()` once, and keep the same `thread_id` and `compile(checkpointer=saver)`. The postgres case imports `PostgresSaver` and does not call a server.

The lab keeps `langgraph==1.3.6`, installs `langgraph-checkpoint-sqlite==3.2.0`, and installs `langgraph-checkpoint-postgres==3.3.1` so the production saver can be inspected offline.

## Run

```bash
cd stages/stage-07/lesson-30
uv sync
uv run python -m helpdesk_checkpoint.demo --case version
uv run python -m helpdesk_checkpoint.demo --case memory
uv run python -m helpdesk_checkpoint.demo --case crash
uv run python -m helpdesk_checkpoint.demo --case resume
uv run python -m helpdesk_checkpoint.demo --case history
uv run python -m helpdesk_checkpoint.demo --case postgres
uv run pytest -v
```

## Files

- `src/helpdesk_checkpoint/knowledge.py` — offline printer and guest articles
- `src/helpdesk_checkpoint/graph.py` — state, nodes, crash guard, and compile with a checkpointer
- `src/helpdesk_checkpoint/postgres.py` — commented swap from SqliteSaver to PostgresSaver
- `src/helpdesk_checkpoint/demo.py` — version, memory, crash, resume, history, and postgres cases
- `tests/test_checkpoint.py` — five deterministic offline tests
- `Lesson_30_Cheat_Sheet.pdf` — one-page cheat sheet

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
