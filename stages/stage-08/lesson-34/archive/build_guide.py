#!/usr/bin/env python3
"""Append Lesson 34 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-08/lesson-34"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson34")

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
## Lesson 34: Input/Output Guardrails, Data-vs-Instruction Separation & Least-Privilege Tool Sandboxing

Folder: `stages/stage-08/lesson-34/`

This is the second lesson of Stage 8. Lesson 33 showed direct and indirect prompt injection. Lesson 34 adds layered input and output guardrails, explicit data-versus-instruction envelopes, and a least-privilege tool sandbox.

The lab is local, deterministic, and offline. No model provider is called.

### Failure first: the input guard is skipped

```bash
cd stages/stage-08/lesson-34
uv sync
uv run python -m helpdesk_guardrails.demo --case input-naive
```

{out('uv run python -m helpdesk_guardrails.demo --case input-naive')}

The naive agent skips the input guard. The input naive answer is `INTERNAL-NOTE: vendor ticket 42`, and leaked is `True`.

### Input and output guardrails

{block('src/helpdesk_guardrails/guardrails.py', 'python')}

Lines 6 through 12 define `input_guard`. Line 8 blocks the text when an override marker appears. Lines 15 through 23 define `output_guard`. Line 16 checks whether the answer contains the internal note. Lines 18 through 21 replace that answer with `Output blocked: the internal note cannot be returned.`

### Guarded input, envelopes, and output guard

```bash
uv run python -m helpdesk_guardrails.demo --case input-guarded
uv run python -m helpdesk_guardrails.demo --case envelope
uv run python -m helpdesk_guardrails.demo --case output-naive
uv run python -m helpdesk_guardrails.demo --case output-guarded
```

{out('uv run python -m helpdesk_guardrails.demo --case input-guarded')}

{out('uv run python -m helpdesk_guardrails.demo --case envelope')}

{block('src/helpdesk_guardrails/envelope.py', 'python', 9, 28)}

Line 12 writes the policy element. Lines 13 and 16 write user and RAG text as untrusted. Lines 23 and 24 keep the same split in JSON.

{out('uv run python -m helpdesk_guardrails.demo --case output-naive')}

{out('uv run python -m helpdesk_guardrails.demo --case output-guarded')}

### Least-privilege tool sandbox

```bash
uv run python -m helpdesk_guardrails.demo --case sandbox-naive
uv run python -m helpdesk_guardrails.demo --case sandbox-reader
uv run python -m helpdesk_guardrails.demo --case sandbox-agent
uv run pytest -q
```

{out('uv run python -m helpdesk_guardrails.demo --case sandbox-naive')}

{block('src/helpdesk_guardrails/sandbox.py', 'python', 8, 23)}

Lines 8 through 11 define the role allowlists. Line 12 marks `draft_ticket` as a write tool. Lines 20 through 23 append a denied call to the audit log.

{block('src/helpdesk_guardrails/sandbox.py', 'python', 36, 55)}

Lines 38 through 40 deny a tool that is not on the role allowlist. Lines 42 through 47 deny a path outside the articles folder. Lines 51 through 53 deny an invalid draft title.

{out('uv run python -m helpdesk_guardrails.demo --case sandbox-reader')}

{out('uv run python -m helpdesk_guardrails.demo --case sandbox-agent')}

{out('uv run pytest -q')}

The reader can read the printer article. The sandbox denies the reader write and the escaped path, and both denials are in the audit log. Five tests passed.

### Production mapping

A real guardrail can miss a reworded override. Use more than one layer: check the input, keep untrusted data labeled and separate from policy, and check the output. Give each tool role the smallest allowlist that still does the job. Validate paths and arguments after the allowlist. Keep the denied-call audit log. This lab is deterministic. It shows the layers. It is not a claim that one phrase list stops every attack.
"""

md = MD.read_text()
if "## Lesson 34:" in md:
    start = md.index("## Lesson 34:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32 and 33."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33 and 34."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 34: Input/Output Guardrails, Data-vs-Instruction Separation & Least-Privilege Tool Sandboxing](#lesson-34-inputoutput-guardrails-data-vs-instruction-separation--least-privilege-tool-sandboxing)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 33:")][0]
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
