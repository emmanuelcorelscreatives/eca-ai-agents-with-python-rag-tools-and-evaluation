# Lesson 23: Designing Safe Tool Contracts: Strict Input Schemas, Idempotency, Read-Only vs. Write Tools

This lab continues Stage 6. Lesson 22 built a bounded harness that checks a tool name and its arguments before the tool runs. Lesson 23 adds a typed contract for each tool: a strict input schema, a read-only or write mode, and an idempotency key on every write.

A retry is not a new request. If `create_ticket` runs twice with the same summary and no idempotency key, the naive call stores two tickets, `T-2001` and `T-2002`.

The safe contract checks the call before the tool runs:

1. The tool name must be in the contract table: `lookup_policy` or `create_ticket`.
2. The arguments must be an object. Every required key must be present. No extra key is allowed. Each required value must be non-empty text.
3. A write tool requires `idempotency_key`. A read-only tool does not accept that key.
4. The first write for a key runs `create_ticket` and stores the result.
5. The same key with the same summary replays the stored result. It does not create another ticket.
6. The same key with a different summary is rejected as an idempotency conflict.
7. A new key is a new write, so a second distinct ticket is allowed.
8. `lookup_policy` is read-only. It returns the policy and does not create a ticket.

## Run

```bash
cd stages/stage-06/lesson-23
uv sync
uv run python -m contracts.demo --case naive_retry
uv run python -m contracts.demo --case safe_retry
uv run python -m contracts.demo --case missing_key
uv run python -m contracts.demo --case wrong_type
uv run python -m contracts.demo --case extra_argument
uv run python -m contracts.demo --case read_only
uv run python -m contracts.demo --case key_conflict
uv run python -m contracts.demo --case new_key
uv run pytest -v
```

## Files

- `src/contracts/tools.py` — read-only `lookup_policy` and write tool `create_ticket`
- `src/contracts/contracts.py` — contract table, strict validation, naive call, and safe call
- `src/contracts/demo.py` — the eight recorded cases
- `tests/test_contracts.py` — ten tests

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
