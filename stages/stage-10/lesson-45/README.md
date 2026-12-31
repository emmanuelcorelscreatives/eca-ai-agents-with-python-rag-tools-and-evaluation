# Lesson 45: Cost-Aware Model Routing (Small vs. Frontier Models) & Budget Alerts

**Course:** AI Agents with Python (2027) — Stage 10: Restricted Pilot Deployment & End-to-End Capstone  
**Package:** `pilot_router` (`stages/stage-10/lesson-45`)

## What You Build
A FastAPI pilot service with a cost-aware model router and per-tenant budget guard:
- Routes simple lookups (`<= 12` words, no hard signals) to `mini-2027` (`$0.002`)
- Reserves `frontier-2027` (`$0.030`) for long questions or hard signals (`dispute`, `compare`, `exception`, `escalation`, `damaged`)
- Tracks cumulative per-tenant spend and emits a `warning` alert at `70%` and `exceeded` at `100%`
- Downgrades frontier requests to `mini-2027` (`downgraded=True`) when only the small model fits in remaining budget
- Blocks requests with HTTP `402` (`tier="blocked"`, `cost_usd=0.0`) once the tenant budget is exhausted

## Quick Start
```bash
cd stages/stage-10/lesson-45
uv sync
uv run python -m pilot_router.naive
uv run python -m pilot_router.demo --case route
uv run python -m pilot_router.demo --case alert
uv run python -m pilot_router.demo --case downgrade
uv run python -m pilot_router.demo --case block
uv run pytest -q
```
