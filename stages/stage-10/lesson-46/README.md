# Lesson 46: Capstone Part 1 — Assemble the Help-Desk Agent: Hybrid RAG + MCP Server

**Course:** AI Agents with Python (2027) — Stage 10: Restricted Pilot Deployment & End-to-End Capstone  
**Package:** `capstone_helpdesk` (`stages/stage-10/lesson-46`)

## What You Build
A FastAPI capstone help-desk agent that integrates earlier Hybrid RAG and MCP server stages:
- **Hybrid RAG (`hybrid_rag.py`):** Combines BM25 lexical ranking and semantic concept cosine ranking via Reciprocal Rank Fusion (RRF) so both exact policy codes (`POL-204`) and everyday synonyms (`broken laptop`, `money back`) retrieve the right policies.
- **JSON-RPC 2.0 MCP Server (`mcp_server.py`):** Exposes `search_kb`, `lookup_order`, and `create_ticket` via `tools/list` and `tools/call` with standard `-32601` / `-32602` error handling.
- **Help-Desk Agent (`agent.py` + `app.py`):** Calls MCP tools cleanly, checks order status when an `ORD-` ID appears, retrieves grounded policy citations, opens high-priority tickets (`TKT-1001`) only for escalations, and skips ticket creation for simple policy questions.

## Quick Start
```bash
cd stages/stage-10/lesson-46
uv sync
uv run python -m capstone_helpdesk.naive
uv run python -m capstone_helpdesk.demo --case rag
uv run python -m capstone_helpdesk.demo --case mcp
uv run python -m capstone_helpdesk.demo --case agent
uv run python -m capstone_helpdesk.demo --case policy
uv run pytest -q
```
