# Stage 7 mini-challenge solution

From `stages/stage-07/lesson-32`:

```bash
uv run python - << 'PY'
from helpdesk_handoff.graph import build_graph, start_state
graph = build_graph()
for topic, ticket in [("vpn", "T-400"), ("invoice", "T-500")]:
    out = graph.invoke(start_state(topic, ticket))
    print(topic, out["specialist"], out["handoff"]["to"], out["trace"])
PY
```

Expected:

- `vpn` is in the IT set, so the specialist is `it`, the handoff `to` is `it`, and the trace is `triage`, `handoff:it`, then `it`.
- `invoice` is in the billing set, so the specialist is `billing`, the handoff `to` is `billing`, and the trace is `triage`, `handoff:billing`, then `billing`.
- `vpn` is a known IT topic, so classify returns `it` before the fallback. Escalation is only for a topic that is in neither set.
- Triage writes the envelope and returns `Command(goto=specialist)` before the specialist node runs, so the specialist receives the sender, receiver, ticket id, topic, and reason.
