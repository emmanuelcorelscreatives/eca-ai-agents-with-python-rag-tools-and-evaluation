# Stage 6 mini-challenge solution

From `stages/stage-06/lesson-26`:

```bash
uv run python -m helpdesk_mcp.demo --case cycle
```

Expected:

- Step 1 executes `search_knowledge` with query `guest`.
- Step 2 executes `search_knowledge` with query `printer`.
- Step 3 proposes query `guest` again. The decision is blocked, and the observation says the repeated tool call was not sent.
- Calls executed is 2.
- The guard result says stopped, repeated tool call detected.
- A previous-call check would compare step 3 with printer, see a different query, and send the guest search again. The seen set remembers the guest signature from step 1, so the history check blocks it.
