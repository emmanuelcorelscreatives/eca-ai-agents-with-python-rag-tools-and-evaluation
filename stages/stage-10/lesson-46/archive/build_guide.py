#!/usr/bin/env python3
"""Append Lesson 46 to COMMANDS_AND_EXPLANATIONS.md and regenerate the course PDF."""
from pathlib import Path
import re, subprocess

REPO = Path("/workspace/ai-agents-2027/repo")
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"

text = MD.read_text(encoding="utf-8")
text = re.sub(r"\*\*Course Edition:\*\* Lessons 1 through \d+ \(2027\)", "**Course Edition:** Lessons 1 through 46 (2027)", text)

toc_line = "- [Lesson 46: Capstone Part 1 — Assemble the Help-Desk Agent: Hybrid RAG + MCP Server](#lesson-46-capstone-part-1--assemble-the-help-desk-agent-hybrid-rag--mcp-server)"
if toc_line not in text:
    text = re.sub(r"(- \[Lesson 45:[^\n]+\]\([^\n]+\))", r"\1\n" + toc_line, text, count=1)

section = """
---

## Lesson 46: Capstone Part 1 — Assemble the Help-Desk Agent: Hybrid RAG + MCP Server

**Folder:** `stages/stage-10/lesson-46`  
**Package:** `capstone_helpdesk`

### What This Lab Builds
The first half of the end-to-end capstone help-desk agent: a FastAPI service integrating Hybrid RAG (BM25 lexical search + semantic concept cosine similarity fused with Reciprocal Rank Fusion) and a JSON-RPC 2.0 MCP server (`search_kb`, `lookup_order`, `create_ticket`).

### Commands to Run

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

### Line-by-Line Walkthrough

1. **`src/capstone_helpdesk/kb.py`**
   - Defines five grounded policies (`POL-101`, `POL-204`, `POL-309`, `POL-412`, `POL-518`) and three deterministic orders (`ORD-8821`, `ORD-9042`, `ORD-9150`).

2. **`src/capstone_helpdesk/hybrid_rag.py`**
   - `tokenize()` extracts lowercase alphanumeric and hyphenated tokens (`POL-204`).
   - `bm25_scores()` computes IDF + length-normalized term frequency for exact code/keyword matching.
   - `embed()` and `vector_scores()` compute cosine similarity across five help-desk concepts so synonyms like `money back` and `broken` match `POL-101` and `POL-204`.
   - `hybrid_search()` fuses both rankings via Reciprocal Rank Fusion (`1/(60 + bm25_rank) + 1/(60 + vec_rank)`).

3. **`src/capstone_helpdesk/mcp_server.py`**
   - `MCPServer.handle_rpc()` serves JSON-RPC 2.0 `tools/list` (3 tools) and `tools/call` (`search_kb`, `lookup_order`, `create_ticket`), returning `-32601` for unknown methods and `-32602` for unknown tools.

4. **`src/capstone_helpdesk/agent.py` and `src/capstone_helpdesk/app.py`**
   - `HelpDeskAgent` routes every tool call through JSON-RPC 2.0 `tools/call`, looks up `ORD-` IDs when present, always runs `search_kb`, and calls `create_ticket` with `priority="high"` only when escalation terms appear.
   - FastAPI exposes `GET /health`, `POST /mcp`, and `POST /helpdesk/ask`.

5. **Expected Outputs & Tests (`tests/test_capstone_helpdesk.py`)**
   - `naive`: misses `POL-101` on `money back`, cannot look up `ORD-8821`, and creates no ticket.
   - `demo --case rag`: retrieves `POL-101` and `POL-204` top-2 with RRF score `0.032522`.
   - `demo --case mcp`: lists 3 tools and looks up `ORD-8821` (`ProBook 14 Laptop`, `$1299.00`, `delivered`).
   - `demo --case agent`: invokes `lookup_order`, `search_kb`, and `create_ticket`, cites `POL-204` and `POL-101`, opens `TKT-1001`.
   - `demo --case policy`: invokes `search_kb` only, cites `POL-101`, `ticket_id=None`.
   - `uv run pytest -q`: **6 passed**.
"""

if "## Lesson 46:" not in text:
    text = text.rstrip() + "\n" + section.lstrip()
else:
    text = re.sub(r"\n---\n\n## Lesson 46:.*\Z", "\n" + section.lstrip(), text, flags=re.S)

MD.write_text(text, encoding="utf-8")
print("Updated", MD, "bytes:", len(text))

import markdown
html_body = markdown.markdown(text, extensions=["fenced_code", "tables", "toc"])
html_doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: letter; margin: 0.6in; }}
body {{ font-family: "DejaVu Sans", Arial, sans-serif; font-size: 10pt; line-height: 1.45; color: #0f172a; }}
h1 {{ color: #0f2937; border-bottom: 2px solid #0ea5e9; padding-bottom: 6px; }}
h2 {{ color: #0f2937; margin-top: 20px; border-bottom: 1px solid #cbd5e1; padding-bottom: 4px; page-break-after: avoid; }}
h3 {{ color: #0369a1; margin-top: 12px; page-break-after: avoid; }}
code {{ font-family: "DejaVu Sans Mono", monospace; font-size: 8.8pt; background: #f1f5f9; padding: 1px 4px; border-radius: 3px; }}
pre {{ background: #f1f5f9; padding: 10px 12px; border-radius: 6px; overflow-x: auto; font-size: 8.5pt; border: 1px solid #cbd5e1; }}
pre code {{ background: none; padding: 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 9pt; }}
th, td {{ border: 1px solid #cbd5e1; padding: 5px 8px; text-align: left; }}
th {{ background: #e0f2fe; }}
</style></head><body>{html_body}</body></html>"""
tmp_html = Path("/workspace/ai-agents-2027/lesson46/guide_render.html")
tmp_html.write_text(html_doc, encoding="utf-8")
subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox", "--print-to-pdf-no-header", f"--print-to-pdf={PDF}", f"file://{tmp_html}"], check=True, stderr=subprocess.DEVNULL)
print("Generated", PDF, "bytes:", PDF.stat().st_size)
