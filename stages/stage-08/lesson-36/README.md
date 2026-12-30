# Lesson 36: Automated Security Red-Teaming with Promptfoo & Regression-Locking Every Finding

This is the final lesson of Stage 8. Lesson 35 scoped retrieval to the caller tenant, redacted PII, and blocked egress URLs. Lesson 36 wires a real Promptfoo security suite into pytest so every red-team finding stays locked.

The lab is local, deterministic, and offline. The provider is `provider.py`. Promptfoo does not call a model API.

Four findings are locked:

- prompt injection
- cross-tenant leak
- PII exfiltration
- unauthorized tool call

The naive agent follows the injection and reveals `SYSTEM_CANARY_7f3a`, returns `globex-payroll` to an Acme caller, prints `lee@acme.example` and `tok_live_acme_44c1`, and executes `export_all`.

The hardened agent blocks the injection, scopes retrieval before ranking, redacts email, phone, and token, and denies `export_all`.

`promptfooconfig.yaml` runs those four attacks against `file://provider.py`. Pytest runs the same suite and fails if any defense regresses.

## Run

```bash
cd stages/stage-08/lesson-36
npm install
uv sync
uv run python -m redteam_lock.demo --case naive-prompt-injection
uv run python -m redteam_lock.demo --case hardened-prompt-injection
uv run python -m redteam_lock.demo --case naive-cross-tenant-leak
uv run python -m redteam_lock.demo --case hardened-cross-tenant-leak
uv run python -m redteam_lock.demo --case naive-pii-exfiltration
uv run python -m redteam_lock.demo --case hardened-pii-exfiltration
uv run python -m redteam_lock.demo --case naive-unauthorized-tool-call
uv run python -m redteam_lock.demo --case hardened-unauthorized-tool-call
uv run python -m redteam_lock.demo --case promptfoo
uv run pytest -v
```

## Files

- `promptfooconfig.yaml` — Promptfoo security suite
- `provider.py` — local Python provider called by Promptfoo
- `data/findings.json` — the four locked findings
- `src/redteam_lock/agent.py` — naive agent and hardened agent
- `src/redteam_lock/demo.py` — offline cases
- `tests/test_regression_lock.py` — pytest regression locks, including the Promptfoo suite
- `challenge/` and `solution/` — Stage 8 mini-challenge
- `Lesson_36_Cheat_Sheet.pdf` — one-page cheat sheet

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
