# Lesson 32: Multi-Agent Handoffs & Routing (Comparing Custom Harness, PydanticAI, LangGraph & OpenAI Agents SDK)

This is the final lesson of Stage 7. Lesson 31 paused a ticket with `interrupt()` until a reviewer approved or rejected it. That pause waited for a person. Lesson 32 routes a ticket from a triage node to a billing, IT, or escalation specialist, and it records the handoff envelope and the trace.

The general agent answers the refund ticket and never hands off. The naive specialist is `general`, the naive handoff is `None`, and the naive trace is `general`.

The router:

1. Classifies the topic. `invoice`, `refund`, and `billing` go to billing. `printer`, `vpn`, and `password` go to IT. Anything else goes to escalation.
2. Builds an envelope with `from`, `to`, `ticket_id`, `topic`, and `reason`.
3. Returns `Command(goto=specialist)` so LangGraph jumps to that specialist.
4. Lets the specialist write its answer and append its name to the trace.

Refund on ticket `T-100` goes to billing. Printer on ticket `T-200` goes to IT. Unknown on ticket `T-300` goes to escalation.

`compare.py` prints an offline comparison of Custom Harness, PydanticAI, LangGraph, and the OpenAI Agents SDK, and says when to choose each in 2027. The lab runs the LangGraph router. It does not call the other frameworks.

The lab keeps `langgraph==1.3.6`.

## Run

```bash
cd stages/stage-07/lesson-32
uv sync
uv run python -m helpdesk_handoff.demo --case version
uv run python -m helpdesk_handoff.demo --case naive
uv run python -m helpdesk_handoff.demo --case billing
uv run python -m helpdesk_handoff.demo --case it
uv run python -m helpdesk_handoff.demo --case escalation
uv run python -m helpdesk_handoff.demo --case compare
uv run pytest -v
```

## Files

- `src/helpdesk_handoff/naive.py` — one general agent that never hands off
- `src/helpdesk_handoff/graph.py` — triage router, envelope, and specialist nodes
- `src/helpdesk_handoff/compare.py` — four-framework comparison matrix
- `src/helpdesk_handoff/demo.py` — version, naive, billing, IT, escalation, and compare cases
- `tests/test_handoff.py` — five deterministic offline tests
- `challenge/` — Stage 7 mini-challenge
- `solution/` — Stage 7 mini-challenge solution
- `Lesson_32_Cheat_Sheet.pdf` — one-page cheat sheet

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
