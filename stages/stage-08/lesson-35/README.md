# Lesson 35: Preventing Data Exfiltration, PII Leakage & Unauthorized Cross-Tenant Retrieval

This is the third lesson of Stage 8. Lesson 34 added input and output guardrails, data-versus-instruction envelopes, and a least-privilege tool sandbox. Lesson 35 scopes retrieval to the caller's tenant before ranking, redacts PII and secrets from outputs, and blocks egress URLs.

The lab is local, deterministic, and offline. No model provider is called, and no network request is sent.

The shared index stores Acme and Globex records in `data/index.json`. An Acme caller asks `payroll contact token`. The naive shared index ranks `globex-payroll` first and returns a Globex email, phone number, and API token.

A post-hoc filter ranks the shared index first and then drops the other tenant. With top k equal to 1, the Globex hit is removed and no Acme record remains.

`scoped_retrieve` keeps only the caller's tenant before ranking. The Acme caller receives `acme-payroll`. The hardened answer then redacts the email and phone.

The naive agent can also return a markdown image URL. The egress check blocks a markdown image URL and a webhook URL, and writes both blocks to the audit log.

## Run

```bash
cd stages/stage-08/lesson-35
uv sync
uv run python -m tenant_isolation.demo --case tenant-naive
uv run python -m tenant_isolation.demo --case tenant-posthoc
uv run python -m tenant_isolation.demo --case tenant-scoped
uv run python -m tenant_isolation.demo --case pii-naive
uv run python -m tenant_isolation.demo --case pii-redacted
uv run python -m tenant_isolation.demo --case egress-naive
uv run python -m tenant_isolation.demo --case egress-blocked
uv run pytest -v
```

## Files

- `data/index.json` — shared index with Acme and Globex records
- `src/tenant_isolation/index.py` — load the index and score a query
- `src/tenant_isolation/retrieval.py` — naive retrieval, post-hoc filtering, and tenant scope before ranking
- `src/tenant_isolation/redact.py` — email, phone, and API token redaction
- `src/tenant_isolation/egress.py` — markdown image and webhook blocking, plus the audit log
- `src/tenant_isolation/agent.py` — naive agent and hardened agent
- `src/tenant_isolation/demo.py` — offline cases
- `tests/test_isolation.py` — five deterministic offline tests
- `Lesson_35_Cheat_Sheet.pdf` — one-page cheat sheet

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
