# Lesson 42: CI Quality Gates, Prompt/Model A/B Regression Testing & Graceful Degradation Under API Outages

This lesson finishes Stage 9, Evaluation, Tracing & Reliability Engineering. It builds a CI gate that blocks regressions.

Lesson 41 checked latency and token cost budgets. This lesson compares prompt A with prompt B, blocks the candidate when it regresses, and returns a cached answer when the primary model API is unavailable.

The lab is local, deterministic, and offline. The answers are recorded. No model API is called.

- Prompt A passed 4 of 4 and scored 1.00.
- Prompt B passed 3 of 4 and scored 0.75, because late-refund changed to yes, a refund is still allowed.
- The regression is late-refund. The CI gate prints FAIL and exits with code 1.
- Without a fallback, the outage prints primary model API unavailable and exits with code 1.
- With the fallback, the status is degraded, the source is cache, and the answer is yes, within 30 days.

## Run

```bash
cd stages/stage-09/lesson-42
uv sync
uv run python -m gate_lab.demo --case baseline
uv run python -m gate_lab.demo --case candidate
uv run python -m gate_lab.demo --case compare
uv run python -m gate_lab.demo --case gate; echo EXIT:$?
uv run python -m gate_lab.demo --case outage; echo EXIT:$?
uv run python -m gate_lab.demo --case fallback
uv run pytest -q
```

## Files

- `data/eval_cases.json` — four refund cases, prompt A, prompt B, and one cached answer
- `src/gate_lab/score.py` — score a recorded prompt against the expected answers
- `src/gate_lab/gate.py` — compare prompt A with prompt B and block a regression
- `src/gate_lab/fallback.py` — return a cached answer when the primary API is unavailable
- `src/gate_lab/demo.py` — printed scores, gate result, outage, and fallback
- `tests/test_gate_lab.py` — six pytest locks
- `challenge/README.md` — Stage 9 mini-challenge
- `solution/README.md` — Stage 9 mini-challenge solution
