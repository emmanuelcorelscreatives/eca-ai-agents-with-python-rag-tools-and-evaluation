# Lesson 47: Capstone Part 2 — LangGraph Human-in-the-Loop Ticket Approvals + Security Defenses

**Course:** AI Agents with Python (2027) — Stage 10: Restricted Pilot Deployment & End-to-End Capstone  
**Package:** `capstone_hitl` (`stages/stage-10/lesson-47`)

## What You Build
Extends the Lesson 46 help-desk agent with a real LangGraph `StateGraph` (`MemorySaver` + `interrupt()` / `Command(resume=...)`) and three layered security defenses:
- **Prompt-Injection Filtering (`security.py`):** Blocks injection attempts (`ignore previous instructions`, `bypass approval`, `delete_db`, etc.) before any tool runs.
- **Tool Allowlist (`security.py` + `mcp_server.py`):** Enforces `ALLOWED_TOOLS = {"search_kb", "lookup_order", "create_ticket"}` on every call.
- **LangGraph Human-in-the-Loop Approvals (`graph.py` + `app.py`):** Pauses high-priority ticket actions at `interrupt()` (`status="awaiting_approval"`) until a human approves or rejects via `POST /approve/{thread_id}`.
- **Output PII Redaction (`security.py`):** Redacts emails, card numbers, and secrets (`[REDACTED_EMAIL]`, etc.) before returning any response.

## Quick Start
```bash
cd stages/stage-10/lesson-47
uv sync
uv run python -m capstone_hitl.naive
uv run python -m capstone_hitl.demo --case approve
uv run python -m capstone_hitl.demo --case reject
uv run python -m capstone_hitl.demo --case injection
uv run python -m capstone_hitl.demo --case allowlist
uv run pytest -q
```
