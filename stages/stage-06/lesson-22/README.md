# Lesson 22: Tool Calling from First Principles: Building an Explicit, Bounded Python Agent Harness

This lab opens Stage 6, Tool Calling, MCP Servers & Custom Agent Loops. It builds a minimal agent harness in plain Python, without a framework.

The model only proposes. The harness decides whether a proposal may run.

A scripted model proposes `reset_password` for user `ada`. That name is not in the tool registry. The naive harness treats the proposal as permission to act, records `claimed success for unregistered tool reset_password`, and then prints `Password reset for ada is complete.`

The bounded harness checks the proposal before any tool runs:

1. The proposal must be a tool call with a name.
2. The name must be in the registry: `lookup_policy` or `ticket_status`.
3. The arguments must be an object, must include every required key, must not include an extra key, and each required value must be text.
4. A rejected call stops the turn. The harness does not execute it, and it does not accept a later sentence that claims the action succeeded.
5. A valid call runs, and the observation is appended to the transcript.
6. The loop is a `for` loop over a step budget of 3. If the model keeps proposing the same lookup, the harness stops with `Stopped: the step budget is exhausted.`

The scripted model is deterministic. It does not call a language model.

## Run

```bash
cd stages/stage-06/lesson-22
uv sync
uv run python -m harness.demo --view naive --case unknown_tool
uv run python -m harness.demo --view naive --case runaway
uv run python -m harness.demo --view harness --case guest_wifi
uv run python -m harness.demo --view harness --case unknown_tool
uv run python -m harness.demo --view harness --case missing_argument
uv run python -m harness.demo --view harness --case wrong_type
uv run python -m harness.demo --view harness --case runaway
uv run python -m harness.demo --view harness --case ticket
uv run pytest -v
```

## What the runs show

- The naive unknown-tool run claims success for `reset_password` and answers `Password reset for ada is complete.`
- The naive runaway run repeats `lookup_policy` six times. The loop itself has no step budget. The demo stops after six repeats only so the recording can end.
- The bounded guest Wi-Fi run executes `lookup_policy` and answers `The guest network is for visitors and does not reach internal systems.`
- The bounded unknown-tool run rejects `reset_password` and answers `Rejected: unknown tool reset_password.`
- A missing `topic` is rejected. A numeric `topic` is rejected.
- The runaway case stops after 3 steps.
- The ticket case executes `ticket_status` and answers `Ticket T-1042 is open and waiting for the network team.`
