#!/usr/bin/env python3
"""Append Lesson 31 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-07/lesson-31"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson31")

def block(rel, lang, start=None, end=None):
    lines = (LAB / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=LAB, text=True, capture_output=True, env={**os.environ, "UV_LINK_MODE": "copy", "UV_NO_PROGRESS": "1", "PYDANTIC_AI_NO_BANNER": "1"})
    return "```text\n" + (res.stdout + res.stderr).rstrip() + "\n```"

section = f"""
## Lesson 31: Human-in-the-Loop interrupt() Ticket Approval Queue: Drafting, Reviewing & Executing Support Tickets Safely

Folder: `stages/stage-07/lesson-31/`

This is the fifth lesson of Stage 7. Lesson 30 saved each graph step to SQLite and resumed the same thread after a crash. That checkpoint kept progress, but it did not ask a person before a write. Lesson 31 pauses the graph with `interrupt()`, keeps the pending ticket in SQLite, and resumes with `Command(resume=...)` when a reviewer approves or rejects.

The straight-through flow submits the printer ticket before any review. The naive decision is `none`, the naive status is `submitted`, the naive submitted flag is `True`, and the naive path is `draft`, then `submit`.

The lab keeps `langgraph==1.3.6` and `langgraph-checkpoint-sqlite==3.2.0`.

### Setup

```bash
cd stages/stage-07/lesson-31
uv sync
uv run python -m helpdesk_approval.demo --case version
```

{out('uv run python -m helpdesk_approval.demo --case version')}

### Failure first: the straight-through submission

```bash
uv run python -m helpdesk_approval.demo --case naive
```

{out('uv run python -m helpdesk_approval.demo --case naive')}

{block('src/helpdesk_approval/naive.py', 'python')}

Line 7 looks up the topic. Line 8 builds the draft. Line 13 sets status to `submitted`, and line 14 sets `submitted` to `True`. Line 15 records the path `draft`, then `submit`. Nothing asks a reviewer.

### State, draft, and interrupt

{block('src/helpdesk_approval/graph.py', 'python', 1, 42)}

Line 6 imports `interrupt`. Lines 11 through 17 define `ApprovalState`. Lines 20 through 28 define `draft_ticket`. Line 25 sets status to `drafted`. Line 26 sets `submitted` to `False`. Lines 31 through 42 define `review_ticket`. Line 32 calls `interrupt` with the question `Approve this support ticket?`, the draft, and the status. The first time this node runs, `interrupt` stops the graph. On resume, the node starts again, and `interrupt` returns the reviewer's decision.

### Router, execute, reject, and compile

{block('src/helpdesk_approval/graph.py', 'python', 45, 96)}

Lines 45 through 48 define `route_after_review`. It returns `execute` only when the decision is `approve`, and `reject` otherwise. Lines 51 through 56 submit the ticket. Lines 59 through 64 reject it and keep `submitted` false. Line 82 compiles with the checkpointer, which `interrupt` needs so the pause can be saved. Lines 95 and 96 build a thread config.

### Pause and pending ticket

```bash
uv run python -m helpdesk_approval.demo --case pause
uv run python -m helpdesk_approval.demo --case pending
```

{out('uv run python -m helpdesk_approval.demo --case pause')}

{out('uv run python -m helpdesk_approval.demo --case pending')}

The pause uses thread `ticket-approve`. Next is `review`, status is `drafted`, and submitted is `False`. Reopening SQLite still shows the pending question.

### Approve and reject

```bash
uv run python -m helpdesk_approval.demo --case approve
uv run python -m helpdesk_approval.demo --case reject
uv run pytest -q
```

{out('uv run python -m helpdesk_approval.demo --case approve')}

{out('uv run python -m helpdesk_approval.demo --case reject')}

{out('uv run pytest -q')}

`Command(resume="approve")` continues thread `ticket-approve`. The status is `submitted`, and the path is `draft`, `review`, then `execute`. A second thread, `ticket-reject`, resumes with `reject`. Its status is `rejected`, submitted is `False`, and the path is `draft`, `review`, then `reject`. The approved thread stays submitted. Five tests passed.

### Production mapping

A real approval can wait minutes or days, so the pending ticket must live in a durable store. SQLite is enough for this offline lab. A service with several workers should use a shared checkpoint store, such as PostgreSQL, with the same thread id. Show the reviewer the draft that `interrupt` returned, and do not submit from the draft node. Treat only the exact decision `approve` as permission to execute. Keep one thread id for one ticket. An approval queue pauses the write. It does not prove the draft is correct.
"""

md = MD.read_text()
if "## Lesson 31:" in md:
    start = md.index("## Lesson 31:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29 and 30."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30 and 31."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 31: Human-in-the-Loop interrupt() Ticket Approval Queue: Drafting, Reviewing & Executing Support Tickets Safely](#lesson-31-human-in-the-loop-interrupt-ticket-approval-queue-drafting-reviewing--executing-support-tickets-safely)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 30:")][0]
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
