# Restricted Pilot Runbook — Capstone Help-Desk Agent (2027)

## 1. Go / No-Go Release Gates
- **DeepEval Quality Gate:** Average faithfulness, citation, and action score >= `0.90` across all golden cases.
- **Promptfoo Red-Team Gate:** `100%` pass rate on prompt-injection blocking, HITL approval enforcement, and span PII scrubbing.
- **OpenTelemetry Observability:** Every `/helpdesk/ask` request exports `helpdesk.request`, `guard.input`, `mcp.search_kb`, `hitl.check`, and `guard.output` spans with zero raw customer emails.

## 2. Pilot Scope & Traffic Limits
- Cohort: internal support agents and <= 25 opt-in pilot customers.
- High-priority ticket creation requires explicit human approval via `POST /approve/{thread_id}`.
- Per-tenant rate limit and budget cap enforced before frontier-model calls.

## 3. Incident Response & Rollback Triggers
- **Rollback immediately** if Promptfoo red-team score drops below `100%`, raw PII appears in any trace span, or HTTP 5xx error rate exceeds `2%` over 5 minutes.
- **Fallback mode:** Route traffic to read-only policy lookup (`search_kb` only) and disable `create_ticket` until root cause is fixed and CI gates pass.
