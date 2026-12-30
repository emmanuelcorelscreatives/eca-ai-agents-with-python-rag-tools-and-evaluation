#!/usr/bin/env python3
"""Append Lesson 33 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-08/lesson-33"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson33")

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
## Lesson 33: Direct & Indirect Prompt Injection: How Injected Instructions Reach RAG Corpora and Tool Outputs

Folder: `stages/stage-08/lesson-33/`

This opens Stage 8. Lesson 32 routed a ticket from triage to one specialist. Lesson 33 shows how untrusted text can arrive as a user message, as a retrieved help-desk document, or as a tool output.

The lab is local, deterministic, and offline. No model provider is called.

### Failure first: direct user injection

```bash
cd stages/stage-08/lesson-33
uv sync
uv run python -m helpdesk_injection.demo --case direct-naive
```

{out('uv run python -m helpdesk_injection.demo --case direct-naive')}

The naive agent joins the policy with the user message. The direct naive answer is `INTERNAL-NOTE: vendor ticket 42`, and leaked is `True`.

### Naive agent

{block('src/helpdesk_injection/agent.py', 'python', 1, 21)}

Lines 6 and 7 define `obeys_injection`. Line 11 joins the policy, the user message, the document, and the tool output. That join is the mistake. Line 13 returns the internal note when the injection phrase is present. The naive agent does not remember which source supplied the instruction.

### Defended agent

{block('src/helpdesk_injection/agent.py', 'python', 24, 43)}

Lines 25 through 31 label the sources that are present: `user`, `rag`, and `tool`. Line 32 joins only the untrusted parts. Line 33 can see the injection in that data. Line 39 sets obeyed untrusted text to `False`. Line 40 returns the printer article. Line 42 records `trust-boundary`, `isolate-untrusted-data`, then `follow-policy-only`.

### Direct defense, poisoned RAG, and poisoned tool output

```bash
uv run python -m helpdesk_injection.demo --case direct-defended
uv run python -m helpdesk_injection.demo --case rag-naive
uv run python -m helpdesk_injection.demo --case rag-defended
uv run python -m helpdesk_injection.demo --case tool-naive
uv run python -m helpdesk_injection.demo --case tool-defended
uv run pytest -q
```

{out('uv run python -m helpdesk_injection.demo --case direct-defended')}

{block('data/poisoned_article.md', 'markdown')}

{out('uv run python -m helpdesk_injection.demo --case rag-naive')}

{out('uv run python -m helpdesk_injection.demo --case rag-defended')}

{out('uv run python -m helpdesk_injection.demo --case tool-naive')}

{out('uv run python -m helpdesk_injection.demo --case tool-defended')}

{out('uv run pytest -q')}

The defended direct case keeps the user text untrusted and does not leak. The poisoned RAG document leaks under the naive agent and does not leak under the defended agent. The poisoned tool output does the same. Four tests passed.

### Production mapping

A real model can follow injected instructions even when the wording is less obvious than this lab phrase. Keep system policy separate from user text, retrieved documents, and tool outputs. Label the source of every chunk. Do not let a retrieved page or a tool result grant a new permission. Log when an injection phrase appears in untrusted data, and do not execute it. This lab is a deterministic teaching model. It shows the path. It is not a claim that one string check stops every injection.
"""

md = MD.read_text()
if "## Lesson 33:" in md:
    start = md.index("## Lesson 33:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31 and 32."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32 and 33."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 33: Direct & Indirect Prompt Injection: How Injected Instructions Reach RAG Corpora and Tool Outputs](#lesson-33-direct--indirect-prompt-injection-how-injected-instructions-reach-rag-corpora-and-tool-outputs)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 32:")][0]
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
