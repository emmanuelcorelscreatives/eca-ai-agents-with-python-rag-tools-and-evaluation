#!/usr/bin/env python3
"""Append Lesson 32 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-07/lesson-32"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson32")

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
## Lesson 32: Multi-Agent Handoffs & Routing (Comparing Custom Harness, PydanticAI, LangGraph & OpenAI Agents SDK)

Folder: `stages/stage-07/lesson-32/`

This is the final lesson of Stage 7. Lesson 31 paused a ticket with `interrupt()` until a reviewer approved or rejected it. That pause waited for a person. Lesson 32 routes a ticket from a triage node to a billing, IT, or escalation specialist, and it records the handoff envelope and the trace.

The general agent answers the refund ticket and never hands off. The naive specialist is `general`, the naive handoff is `None`, and the naive trace is `general`.

The lab keeps `langgraph==1.3.6`. Routing is deterministic and offline. No model provider is called.

### Setup

```bash
cd stages/stage-07/lesson-32
uv sync
uv run python -m helpdesk_handoff.demo --case version
```

{out('uv run python -m helpdesk_handoff.demo --case version')}

### Failure first: one general agent

```bash
uv run python -m helpdesk_handoff.demo --case naive
```

{out('uv run python -m helpdesk_handoff.demo --case naive')}

{block('src/helpdesk_handoff/naive.py', 'python')}

Line 4 defines `answer_everything`. Line 7 sets the specialist to `general`. Line 9 sets the handoff to `None`. Line 10 records the trace `general`. Nothing names a billing, IT, or escalation specialist.

### State, classify, and triage

{block('src/helpdesk_handoff/graph.py', 'python', 1, 46)}

Line 6 imports `Command`. Lines 9 through 15 define `HandoffState`, with ticket id, topic, specialist, answer, handoff, and trace. Lines 18 and 19 list the billing topics and the IT topics. Lines 22 through 27 define `classify`. Line 23 returns billing when the topic is in the billing set. Line 25 returns IT when the topic is in the IT set. Line 27 returns escalation otherwise. Lines 30 through 46 define `triage`. Line 31 calls `classify`. Lines 32 through 38 build the envelope: `from` is triage, `to` is the specialist, and the reason says which topic belongs to which specialist. Line 40 sets `goto` to the specialist. Lines 42 through 44 store the specialist, the envelope, and the trace. The trace gains `triage`, then `handoff:` followed by the specialist name.

### Specialists and compile

{block('src/helpdesk_handoff/graph.py', 'python', 49, 91)}

Lines 49 through 53 define billing. Line 51 writes the billing answer, and line 52 appends `billing` to the trace. Lines 56 through 60 define IT support. Lines 63 through 67 define escalation. Each specialist reads the envelope that triage already stored. It does not classify the topic again. Line 76 connects start to triage. Lines 77 through 79 connect billing, IT, and escalation to end. There is no fixed edge from triage to a specialist, because `Command(goto=...)` chooses the next node. Line 80 compiles the graph.

### Billing, IT, and escalation handoffs

```bash
uv run python -m helpdesk_handoff.demo --case billing
uv run python -m helpdesk_handoff.demo --case it
uv run python -m helpdesk_handoff.demo --case escalation
```

{out('uv run python -m helpdesk_handoff.demo --case billing')}

{out('uv run python -m helpdesk_handoff.demo --case it')}

{out('uv run python -m helpdesk_handoff.demo --case escalation')}

Refund on ticket `T-100` goes to billing. Printer on ticket `T-200` goes to IT. Unknown on ticket `T-300` goes to escalation. Each trace starts with `triage`, then the handoff, then the specialist.

### Framework comparison

{block('src/helpdesk_handoff/compare.py', 'python', 1, 28)}

Lines 5 through 8 describe the custom harness. Choose it when the flow is small and you want every step visible without a framework. Lines 11 through 14 describe PydanticAI. Choose it when the result shape and dependencies must be validated. Lines 17 through 20 describe LangGraph. Choose it when the workflow branches, pauses, or must resume after a crash. Lines 23 through 26 describe the OpenAI Agents SDK. Choose it when the agents already run on that SDK and a handoff is the product feature.

```bash
uv run python -m helpdesk_handoff.demo --case compare
uv run pytest -q
```

{out('uv run python -m helpdesk_handoff.demo --case compare')}

{out('uv run pytest -q')}

This lab runs the LangGraph router. It does not call the other frameworks. Five tests passed.

### Production mapping

A real router may use a model to classify the topic, and that classification can be wrong. Keep the allowed specialists explicit, and send an unknown topic to escalation instead of guessing. Log the envelope, because the trace shows who handed the ticket and who handled it. Do not let two specialists both submit the same ticket. If the handoff must survive a crash, save the graph state with a checkpointer. A framework comparison is a choice about control, typing, durable state, and the SDK you already run. It is not a claim that one framework wins every workflow.
"""

md = MD.read_text()
if "## Lesson 32:" in md:
    start = md.index("## Lesson 32:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30 and 31."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31 and 32."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 32: Multi-Agent Handoffs & Routing (Comparing Custom Harness, PydanticAI, LangGraph & OpenAI Agents SDK)](#lesson-32-multi-agent-handoffs--routing-comparing-custom-harness-pydanticai-langgraph--openai-agents-sdk)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 31:")][0]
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
