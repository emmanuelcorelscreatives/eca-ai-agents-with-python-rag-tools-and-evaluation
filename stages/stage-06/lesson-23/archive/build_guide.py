#!/usr/bin/env python3
"""Append Lesson 23 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-06/lesson-23"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson23")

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
## Lesson 23: Designing Safe Tool Contracts: Strict Input Schemas, Idempotency, Read-Only vs. Write Tools

Folder: `stages/stage-06/lesson-23/`

This lesson continues Stage 6. Lesson 22 built a bounded harness that checks a tool name and its arguments before the tool runs. Lesson 23 adds a typed contract for each tool: a strict input schema, a read-only or write mode, and an idempotency key on every write.

A retry is not a new request. If `create_ticket` runs twice with the same summary and no idempotency key, the naive call stores two tickets, `T-2001` and `T-2002`.

The safe contract checks the call before the tool runs. A write requires an idempotency key. The same key with the same summary replays the stored result. The same key with a different summary is rejected. A read-only lookup does not create a ticket.

### Setup

```bash
cd stages/stage-06/lesson-23
uv sync
```

### Failure first: the naive retry stores two tickets

```bash
uv run python -m contracts.demo --case naive_retry
```

{out('uv run python -m contracts.demo --case naive_retry')}

Step 1 creates ticket T-2001 for Printer is offline. Step 2 runs the same call again and creates ticket T-2002. Tickets stored becomes 2. The naive call never asks whether this summary was already written.

### The tools

{block('src/contracts/tools.py', 'python')}

`lookup_policy` is read-only. It returns the guest Wi-Fi policy, or a sentence saying no policy is stored. It does not append to `TICKETS`. `create_ticket` always writes when it is called. Line 21 builds the ticket id from 2001 plus the number of tickets already stored, so the first ticket is T-2001 and the second is T-2002. The function does not know whether the call is a retry. That decision belongs to the contract.

### The contract table and strict validation

{block('src/contracts/contracts.py', 'python', 1, 46)}

`lookup_policy` has mode `read`, requires `topic` to be text, and does not require an idempotency key. `create_ticket` has mode `write`, requires `summary` to be text, and requires an idempotency key. `validate_arguments` rejects an unknown tool, arguments that are not an object, a missing required key, an extra key, a value that is not text, and empty text. For a write, `idempotency_key` is added to the required keys. If every check passes, the function returns `None`.

### The naive call

{block('src/contracts/contracts.py', 'python', 49, 61)}

The naive call runs the tool with no schema check and no idempotency key. A second call with the same summary reaches `create_ticket` again, and `create_ticket` appends another row.

### The safe call

{block('src/contracts/contracts.py', 'python', 64, 102)}

The safe call validates first. A failed check returns `rejected` and does not run the tool. A read-only tool runs `lookup_policy` and returns `executed read-only`. A write reads the idempotency key and the summary. If the key is new, the write runs and the result is stored. If the key is stored and the summary matches, the stored observation is returned as `replayed`. If the key is stored and the summary is different, the call is rejected as an idempotency conflict.

### The safe retry replays the first ticket

```bash
uv run python -m contracts.demo --case safe_retry
```

{out('uv run python -m contracts.demo --case safe_retry')}

Step 1 executes the write and creates ticket T-2001. Step 2 sends the same summary and the same key, `retry-1`. The decision is `replayed`, the observation is still ticket T-2001, and tickets stored stays 1.

### Missing key, wrong type, and extra argument

```bash
uv run python -m contracts.demo --case missing_key
uv run python -m contracts.demo --case wrong_type
uv run python -m contracts.demo --case extra_argument
```

{out('uv run python -m contracts.demo --case missing_key')}

{out('uv run python -m contracts.demo --case wrong_type')}

{out('uv run python -m contracts.demo --case extra_argument')}

A write without `idempotency_key` is rejected. A numeric summary is rejected because summary must be text. An extra argument named `priority` is rejected. In all three cases, tickets stored stays 0.

### Read-only lookup, key conflict, and a new key

```bash
uv run python -m contracts.demo --case read_only
uv run python -m contracts.demo --case key_conflict
uv run python -m contracts.demo --case new_key
```

{out('uv run python -m contracts.demo --case read_only')}

{out('uv run python -m contracts.demo --case key_conflict')}

{out('uv run python -m contracts.demo --case new_key')}

The read-only lookup returns the guest network sentence and stores no ticket. Reusing `retry-1` with a different summary is rejected, and tickets stored stays 1. A new key, `retry-4`, is a new write and creates ticket T-2002.

### Tests

```bash
uv run pytest -v
```

{out('uv run pytest -v')}

Ten tests pass, covering the naive duplicate ticket, the safe replay, the missing idempotency key, the wrong type, the extra argument, the read-only lookup, the key conflict, the new key, an idempotency key on a read-only tool, and an empty summary.

### Production mapping

Keep idempotency keys in durable storage, so a retry after a restart still finds the first result. The key should come from the caller and should be tied to one intended write. If two retries arrive at the same time, the store must accept the key only once. Do not let a write run without its key, and do not treat a read-only lookup as a write. Log the key, the decision, and whether the result was executed or replayed.
"""

md = MD.read_text()
if "## Lesson 23:" in md:
    start = md.index("## Lesson 23:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21 and 22.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22 and 23.",
)
link = "- [Lesson 23: Designing Safe Tool Contracts: Strict Input Schemas, Idempotency, Read-Only vs. Write Tools](#lesson-23-designing-safe-tool-contracts-strict-input-schemas-idempotency-read-only-vs-write-tools)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 22:")][0]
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
