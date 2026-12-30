# Stage 7 mini-challenge

The router already sends `refund` to billing, `printer` to IT, and `unknown` to escalation.

1. From `stages/stage-07/lesson-32`, add a demo run, or call `build_graph()` yourself, for topic `vpn` with ticket `T-400`, and for topic `invoice` with ticket `T-500`.
2. Record the specialist, the handoff `to` field, and the trace for each ticket.
3. Explain why `vpn` must not go to escalation, and why the envelope is written before the specialist runs.

Do not change the fallback so that an unknown topic is guessed as billing or IT.
