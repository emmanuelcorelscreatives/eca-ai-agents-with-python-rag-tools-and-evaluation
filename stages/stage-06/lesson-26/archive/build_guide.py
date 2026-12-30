#!/usr/bin/env python3
"""Append Lesson 26 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-06/lesson-26"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson26")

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
## Lesson 26: Loop Guards, Max-Step Budgets, Context Compaction & Preventing Infinite Tool-Call Spirals

Folder: `stages/stage-06/lesson-26/`

This lesson closes Stage 6. Lessons 22 through 25 built a bounded harness, safe tool contracts, an MCP tool server, and a discovering MCP client. Lesson 26 adds a step budget, repeated-call detection, and context compaction so a model cannot keep calling the same tool forever.

A naive loop repeats `search_knowledge` with query `guest`. It has no step budget. The demo stops only after 6 repeats, and the context grows from 172 characters to 632 characters.

### Setup

```bash
cd stages/stage-06/lesson-26
uv sync
```

### Failure first: the naive spiral

```bash
uv run python -m helpdesk_mcp.demo --case naive_spiral
```

{out('uv run python -m helpdesk_mcp.demo --case naive_spiral')}

The client discovers `search_knowledge` and `draft_ticket`. Each step executes the same search and returns KB-01 Guest Wi-Fi. Calls executed is 6. The naive result says the demo stopped because the naive loop has no step budget.

### The scripted model

{block('src/helpdesk_mcp/model.py', 'python')}

The model only proposes. `naive_spiral` and `repeat` always propose search knowledge with query guest. `budget` proposes four different queries, so the step budget is what stops it. `cycle` alternates guest and printer. `compact` searches guest, searches printer, and returns a final answer. `healthy` searches guest once and returns the guest Wi-Fi answer.

### The guarded loop

{block('src/helpdesk_mcp/loop.py', 'python')}

`MAX_STEPS` is 3. `signature` joins the tool name to the arguments written as JSON with sorted keys. `render_context` keeps the goal and every observation. `compact_context` keeps the goal and the latest observation, and replaces earlier observations with a count. The loop lists tools before calling. A guarded run blocks a signature that is already in `seen`, including a repeat that is not the previous call. A name that was not discovered is refused. If the guarded steps are used and no final answer arrived, the reason is that the step budget of 3 is exhausted.

### Step budget, repeated call, cycle, compaction, and tests

```bash
uv run python -m helpdesk_mcp.demo --case budget
uv run python -m helpdesk_mcp.demo --case repeat
uv run python -m helpdesk_mcp.demo --case cycle
uv run python -m helpdesk_mcp.demo --case compact
uv run python -m helpdesk_mcp.demo --case healthy
uv run pytest -v
```

{out('uv run python -m helpdesk_mcp.demo --case budget')}

{out('uv run python -m helpdesk_mcp.demo --case repeat')}

{out('uv run python -m helpdesk_mcp.demo --case cycle')}

{out('uv run python -m helpdesk_mcp.demo --case compact')}

{out('uv run python -m helpdesk_mcp.demo --case healthy')}

{out('uv run pytest -v')}

The budget case executes guest, printer, and loaner, then stops because the step budget of 3 is exhausted. Calls executed is 3. Compaction reduces 369 characters to 210 and keeps KB-03 Loaner laptop.

The repeat case executes the guest search once. The second identical proposal is blocked, and calls executed stays 1.

The cycle case executes guest, then printer, then blocks guest when it returns. Calls executed is 2. The seen set remembers the whole history.

The compact case answers after two searches. Context before compaction is 269 characters. Context after compaction is 206 characters, and the text says 1 observation compacted.

The healthy case answers after one call. Nine tests pass.

### Stage 6 mini-challenge

See `challenge/README.md` and `solution/README.md`.

### Production mapping

Normalize signatures before comparing them. Choose the step budget from the task. Keep the goal and any fact the next decision needs when compacting. Log whether the loop stopped for a budget, a repeated call, an undiscovered tool, or a final answer. A stopped loop is not the same as a successful answer.
"""

md = MD.read_text()
if "## Lesson 26:" in md:
    start = md.index("## Lesson 26:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24 and 25.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25 and 26.",
)
link = "- [Lesson 26: Loop Guards, Max-Step Budgets, Context Compaction & Preventing Infinite Tool-Call Spirals](#lesson-26-loop-guards-max-step-budgets-context-compaction--preventing-infinite-tool-call-spirals)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 25:")][0]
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
