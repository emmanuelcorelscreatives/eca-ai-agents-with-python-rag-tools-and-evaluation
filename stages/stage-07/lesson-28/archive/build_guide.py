#!/usr/bin/env python3
"""Append Lesson 28 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-07/lesson-28"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson28")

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
## Lesson 28: PydanticAI Deferred Tool Approvals: Holding Write Actions for Review

Folder: `stages/stage-07/lesson-28/`

This is the second lesson of Stage 7. Lesson 27 built a typed PydanticAI agent with injected dependencies and structured results. A typed result checks the shape of an answer. It does not stop a write tool from running. Lesson 28 holds a write action until a reviewer approves or denies it.

A naive agent drafts a ticket as soon as the model asks. The naive output is `Ticket drafted without review.`, writes is 1, and the write log holds `Printer offline`.

The lab stays offline. `FunctionModel` scripts the lookup, the draft proposal, and the finish. `TestModel` is also offline: it proposes `draft_ticket` with the placeholder title `a`, and `requires_approval=True` still holds that write. The provider name `openai:gpt-4.1` is recorded and is not called. A live run would pass that name to `Agent` and set `OPENAI_API_KEY`.

### Setup

```bash
cd stages/stage-07/lesson-28
uv sync
uv run python -m helpdesk_agent.demo --case version
```

{out('uv run python -m helpdesk_agent.demo --case version')}

### Failure first: the naive write

```bash
uv run python -m helpdesk_agent.demo --case naive
```

{out('uv run python -m helpdesk_agent.demo --case naive')}

The naive agent registers `draft_ticket` without `requires_approval`. The scripted model proposes `draft_ticket` with title `Printer offline`, and the tool runs before any review.

### Naive agent

{block('src/helpdesk_agent/naive.py', 'python')}

Line 5 creates `naive_agent` with `output_type=str`. Line 8 sets `defer_model_check=True`, so the agent can be built before a model is attached. Lines 12 through 15 define `draft_ticket`. Line 12 uses `tool_plain` with no `requires_approval` flag. Line 15 returns `record_draft` of the title.

### Write log

{block('src/helpdesk_agent/store.py', 'python')}

Line 3 creates the `WRITES` list. Lines 6 and 7 clear that list before each case. Lines 10 through 12 append the title and return `drafted:` followed by the title. The write log is the evidence. An empty list means the write tool did not run. `Printer offline` in the list means the write tool ran.

### Approval agent

{block('src/helpdesk_agent/agent.py', 'python')}

Line 1 imports `Agent` and `DeferredToolRequests`. Line 7 stores `PROVIDER_MODEL = "openai:gpt-4.1"`. The comment says the lab never calls a provider. Line 9 creates the agent. Line 10 sets `output_type` to a list of `str` and `DeferredToolRequests`. A normal finish is a string. A held write is a `DeferredToolRequests` object. Lines 11 through 14 tell the model that a draft is a write action and must wait for review. Line 15 defers the model check. Lines 19 through 26 define `lookup_article`. It is a plain tool, so a read runs immediately. Lines 29 through 32 define `draft_ticket`. Line 29 sets `requires_approval=True`. That flag holds the write. Line 32 calls `record_draft` only if the tool is actually executed.

### Scripted model and review decisions

{block('src/helpdesk_agent/demo.py', 'python', 19, 39)}

Line 19 defines `review_script`. Line 21 collects tool returns from the last message. Lines 22 and 23 are the first turn: if there is no tool return, the script calls `lookup_article` with topic `printer`. Lines 24 and 25 are the next turn: after the lookup returns, the script calls `draft_ticket` with title `Printer offline`. Line 26 runs after the draft is approved or denied and returns `finished:` followed by the tool return content. Lines 29 through 34 define the naive script, which calls `draft_ticket` and then says `Ticket drafted without review.` Lines 37 through 39 run the review agent with `FunctionModel`.

{block('src/helpdesk_agent/demo.py', 'python', 65, 97)}

Line 68 reads the tool call id from the held approval. Line 70 builds `DeferredToolResults` with `ToolApproved` for that id. Lines 72 through 75 resume with the earlier message history and those deferred tool results. Line 88 uses `ToolDenied` with the message `Reviewer denied the printer ticket.` The id ties the decision to the held call.

### Hold, approval, denial, provider, and tests

```bash
uv run python -m helpdesk_agent.demo --case hold
uv run python -m helpdesk_agent.demo --case approve
uv run python -m helpdesk_agent.demo --case deny
uv run python -m helpdesk_agent.demo --case provider
uv run pytest -q
```

{out('uv run python -m helpdesk_agent.demo --case hold')}

{out('uv run python -m helpdesk_agent.demo --case approve')}

{out('uv run python -m helpdesk_agent.demo --case deny')}

{out('uv run python -m helpdesk_agent.demo --case provider')}

{out('uv run pytest -q')}

The hold case returns `DeferredToolRequests`. The pending tool is `draft_ticket`, the pending args are title `Printer offline`, approval requests is 1, and writes is 0.

The approve case starts with writes before approval equal to 0. After `ToolApproved`, the output is `finished: drafted: Printer offline`, and writes is 1.

The deny case starts with writes before denial equal to 0. After `ToolDenied`, the output is `finished: Reviewer denied the printer ticket.`, and writes stays 0.

The provider case prints `openai:gpt-4.1`, says the lab model is `FunctionModel`, and says the provider was not called.

Five tests pass. The hold test also checks `TestModel`: it proposes `draft_ticket` with the placeholder title `a`, and the write is still held.

### Production mapping

This lab keeps the held run in memory and answers it in the same process. A production review can happen minutes or hours later, so the message history and the tool call id must be stored durably before the reviewer answers. Approve only the exact call that was shown. If the arguments can change after review, the approval no longer matches the write. A denial should say why, because that message is what the model sees next. Do not treat a held request as a completed ticket. Log who approved or denied the call. A live provider still needs credentials, and a human approval does not make the model's proposed title correct.
"""

md = MD.read_text()
if "## Lesson 28:" in md:
    start = md.index("## Lesson 28:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26 and 27."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27 and 28."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 28: PydanticAI Deferred Tool Approvals: Holding Write Actions for Review](#lesson-28-pydanticai-deferred-tool-approvals-holding-write-actions-for-review)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 27:")][0]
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
