#!/usr/bin/env python3
"""Append Lesson 25 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-06/lesson-25"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson25")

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
## Lesson 25: Consuming MCP Tools & Resource Discovery from a Python Client

Folder: `stages/stage-06/lesson-25/`

This lesson continues Stage 6. Lesson 24 published a Python MCP tool server with `search_knowledge` and `draft_ticket`. Lesson 25 adds a Python client that discovers tools and resources before it calls or reads anything.

A naive client guesses the tool `lookup_article` and the resource `helpdesk://articles`. Neither name was published. The discovering client lists tools, lists resources and resource templates, reads a published URI, and refuses a tool name that was not discovered.

### Setup

```bash
cd stages/stage-06/lesson-25
uv sync
```

### Failure first: guessed names

```bash
uv run python -m helpdesk_mcp.client --case naive_guess
```

{out('uv run python -m helpdesk_mcp.client --case naive_guess')}

The guessed tool is `lookup_article`, and the tool error says unknown tool `lookup_article`. The guessed resource is `helpdesk://articles`, and the resource error says unknown resource `helpdesk://articles`.

### The naive client

{block('src/helpdesk_mcp/naive_client.py', 'python')}

`naive_guess` compares invented names with sets written by hand. It never asks the live server for `list_tools` or `list_resources`.

### Resources on the server

{block('src/helpdesk_mcp/server.py', 'python', 45, 75)}

`helpdesk://knowledge/catalog` returns the three article titles. `helpdesk://policy/drafts` says a drafted ticket is stored and is not submitted. `helpdesk://knowledge/{{article_id}}` is a template. A known template with a missing article id returns a message. A URI that matches neither a static resource nor the template is an unknown resource error.

### The discovering client

{block('src/helpdesk_mcp/client.py', 'python')}

`list_tools` returns the published tool names. `list_resources` returns static resources. `list_resource_templates` returns templates. `read_resource` reads one URI. Before `call_tool`, the client checks that the tool name is in the discovered list. If `lookup_article` is absent, it refuses and sends zero calls.

### Discover tools and resources

```bash
uv run python -m helpdesk_mcp.client --case discover_tools
uv run python -m helpdesk_mcp.client --case discover_resources
```

{out('uv run python -m helpdesk_mcp.client --case discover_tools')}

{out('uv run python -m helpdesk_mcp.client --case discover_resources')}

Two tools are discovered: `search_knowledge`, which requires `query` and is read-only, and `draft_ticket`, which requires `summary` and `idempotency_key`. Two static resources are discovered, plus one template.

### Read resources and call a discovered tool

```bash
uv run python -m helpdesk_mcp.client --case read_catalog
uv run python -m helpdesk_mcp.client --case read_article
uv run python -m helpdesk_mcp.client --case read_missing
uv run python -m helpdesk_mcp.client --case read_unknown
uv run python -m helpdesk_mcp.client --case call_search
uv run python -m helpdesk_mcp.client --case refuse_unknown
uv run pytest -v
```

{out('uv run python -m helpdesk_mcp.client --case read_catalog')}

{out('uv run python -m helpdesk_mcp.client --case read_article')}

{out('uv run python -m helpdesk_mcp.client --case read_missing')}

{out('uv run python -m helpdesk_mcp.client --case read_unknown')}

{out('uv run python -m helpdesk_mcp.client --case call_search')}

{out('uv run python -m helpdesk_mcp.client --case refuse_unknown')}

{out('uv run pytest -v')}

The catalog lists KB-01, KB-02, and KB-03. `helpdesk://knowledge/KB-01` returns the guest Wi-Fi article. `KB-99` matches the template, so the status is ok and the result says no knowledge article matched id KB-99. `helpdesk://articles` is an error: unknown resource. Search runs only because `search_knowledge` was discovered. `lookup_article` is refused, and calls sent is 0. Ten tests pass.

### Production mapping

Authenticate a remote connection before trusting discovery. Refresh tool and resource lists, because they can change. Treat annotations as hints, not as authorization. A readable resource can still contain private text. Log discovered names, the URI that was read, and whether a call was refused.
"""

md = MD.read_text()
if "## Lesson 25:" in md:
    start = md.index("## Lesson 25:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 and 24.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24 and 25.",
)
link = "- [Lesson 25: Consuming MCP Tools & Resource Discovery from a Python Client](#lesson-25-consuming-mcp-tools--resource-discovery-from-a-python-client)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 24:")][0]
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
