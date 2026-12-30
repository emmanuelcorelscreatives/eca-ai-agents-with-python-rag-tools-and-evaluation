#!/usr/bin/env python3
"""Append Lesson 24 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-06/lesson-24"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson24")

def block(rel, lang, start=None, end=None):
    lines = (LAB / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=LAB, text=True, capture_output=True, env={**os.environ, "UV_LINK_MODE": "copy", "UV_NO_PROGRESS": "1"})
    return "```text\n" + (res.stdout + res.stderr).rstrip() + "\n```"

section = f"""
## Lesson 24: Building a Python MCP (Model Context Protocol) Tool Server (Knowledge + Ticketing Tools)

Folder: `stages/stage-06/lesson-24/`

This lesson continues Stage 6. Lessons 22 and 23 built a bounded harness and safe tool contracts inside one program. Lesson 24 publishes two tools from an MCP server: `search_knowledge` and `draft_ticket`.

A direct call has no published tool list. Calling `draft_ticket` twice with summary `Printer is offline` submits `D-3001` and then `D-3002`. The lab uses MCP Python SDK 2.4.1, where the server class is `MCPServer`.

### Setup

```bash
cd stages/stage-06/lesson-24
uv sync
```

### Failure first: a direct call submits the ticket twice

```bash
uv run python -m helpdesk_mcp.demo --case naive_retry
uv run python -m helpdesk_mcp.demo --case naive_unknown
```

{out('uv run python -m helpdesk_mcp.demo --case naive_retry')}

{out('uv run python -m helpdesk_mcp.demo --case naive_unknown')}

The naive retry submits D-3001 and then D-3002. The unknown name `close_ticket` is reported as claimed success.

### Knowledge articles and ticket drafts

{block('src/helpdesk_mcp/knowledge.py', 'python')}

{block('src/helpdesk_mcp/tickets.py', 'python')}

`search_articles` keeps an article when the query appears in its title or text. `draft_ticket` replays a stored result when the key and summary match, rejects the same key with a different summary, and stores a new draft with `submitted` set to false.

### The naive handler

{block('src/helpdesk_mcp/naive.py', 'python')}

The naive handler has no protocol listing, no schema, and no idempotency key. A draft call marks the row as submitted. An unknown name returns claimed success.

### The MCP server

{block('src/helpdesk_mcp/server.py', 'python')}

`MCPServer` is named `helpdesk-tools`. `search_knowledge` is registered as read-only and requires `query`. `draft_ticket` is registered as a write that is idempotent, and it requires `summary` and `idempotency_key`. `mcp.run(transport="stdio")` starts the server on standard input and output.

### List, search, and draft

```bash
uv run python -m helpdesk_mcp.demo --case list_tools
uv run python -m helpdesk_mcp.demo --case search
uv run python -m helpdesk_mcp.demo --case draft
uv run python -m helpdesk_mcp.demo --case draft_retry
```

{out('uv run python -m helpdesk_mcp.demo --case list_tools')}

{out('uv run python -m helpdesk_mcp.demo --case search')}

{out('uv run python -m helpdesk_mcp.demo --case draft')}

{out('uv run python -m helpdesk_mcp.demo --case draft_retry')}

The tool list shows `search_knowledge` as read-only and `draft_ticket` as a write that requires an idempotency key. Search returns KB-01. The first draft stores D-3001. The retry replays D-3001, and drafts stored stays 1.

### Missing key, wrong type, and key conflict

```bash
uv run python -m helpdesk_mcp.demo --case missing_key
uv run python -m helpdesk_mcp.demo --case wrong_type
uv run python -m helpdesk_mcp.demo --case key_conflict
```

{out('uv run python -m helpdesk_mcp.demo --case missing_key')}

{out('uv run python -m helpdesk_mcp.demo --case wrong_type')}

{out('uv run python -m helpdesk_mcp.demo --case key_conflict')}

A missing idempotency key and a numeric summary are errors. Reusing draft-1 with a different summary is rejected, and drafts stored stays 1.

### Tests

```bash
uv run pytest -v
```

{out('uv run pytest -v')}

Ten tests pass, covering the naive duplicate submission, the unknown tool claim, the published tool list, search, the unsubmitted draft, the replay, the missing key, the wrong type, the key conflict, and the unsubmitted flag.

### Production mapping

Keep drafts and idempotency keys in durable storage. Authenticate remote callers. Treat tool annotations as hints, not as the checks themselves. Keep drafts unsubmitted until a separate approval step, and log the tool name, the key, and the decision.
"""

md = MD.read_text()
if "## Lesson 24:" in md:
    start = md.index("## Lesson 24:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 and 23.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 and 24.",
)
link = "- [Lesson 24: Building a Python MCP (Model Context Protocol) Tool Server (Knowledge + Ticketing Tools)](#lesson-24-building-a-python-mcp-model-context-protocol-tool-server-knowledge--ticketing-tools)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 23:")][0]
    md = md.replace(anchor, anchor + "\n" + link)
MD.write_text(md)

css = """
@page { size: A4; margin: 14mm 13mm; }
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111827; }
h1 { font-size: 24pt; color: #0b3b8c; margin-bottom: 4px; }
h2 { font-size: 16pt; color: #0b3b8c; border-bottom: 2px solid #0b3b8c; padding-bottom: 3px; margin-top: 26px; }
h3 { font-size: 12.5pt; color: #0f4c81; margin-top: 18px; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; background: #f1f5f9; padding: 0 3px; border-radius: 3px; }
pre { background: #f6f8fb; border: 1px solid #d6dee8; border-radius: 6px; padding: 8px 10px; white-space: pre-wrap; word-break: break-word; }
pre code { background: none; padding: 0; font-size: 8.6pt; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 9.3pt; }
th, td { border: 1px solid #cbd5e1; padding: 4px 6px; vertical-align: top; text-align: left; }
th { background: #e8eef7; }
"""
body = markdown.markdown(md, extensions=["tables", "fenced_code", "toc"])
hp = BUILD / "guide_render.html"
hp.write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>AI Agents with Python 2027: Commands, Code &amp; Line-by-Line Explanation Guide</title><style>{css}</style></head><body>{body}</body></html>")
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={PDF}", hp.as_uri()], check=True, capture_output=True)
print("guide rebuilt", PDF)
