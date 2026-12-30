#!/usr/bin/env python3
"""Append Lesson 22 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-06/lesson-22"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson22")

def block(rel, lang, start=None, end=None):
    lines = (LAB / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=LAB, text=True, capture_output=True, env={**__import__("os").environ, "UV_LINK_MODE": "copy", "UV_NO_PROGRESS": "1"})
    return "```text\n" + (res.stdout + res.stderr).rstrip() + "\n```"

section = f"""
## Lesson 22: Tool Calling from First Principles: Building an Explicit, Bounded Python Agent Harness

Folder: `stages/stage-06/lesson-22/`

This lesson opens Stage 6, Tool Calling, MCP Servers & Custom Agent Loops. It builds a minimal agent harness in plain Python, without a framework.

The model only proposes. The harness decides whether a proposal may run.

A scripted model proposes `reset_password` for user `ada`. That name is not in the tool registry. The naive harness records `claimed success for unregistered tool reset_password` and answers `Password reset for ada is complete.`

The bounded harness checks the name and the arguments before any tool runs. A rejected call stops the turn. A `for` loop over a step budget of 3 stops a model that keeps proposing the same lookup.

The scripted model is deterministic. It does not call a language model.

### Setup

```bash
cd stages/stage-06/lesson-22
uv sync
```

### Failure first: the naive harness claims success for an unknown tool

```bash
uv run python -m harness.demo --view naive --case unknown_tool
```

{out('uv run python -m harness.demo --view naive --case unknown_tool')}

The naive harness marks `reset_password` as executed without validation. The observation claims success for an unregistered tool. The answer says the password reset for ada is complete.

```bash
uv run python -m harness.demo --view naive --case runaway
```

{out('uv run python -m harness.demo --view naive --case runaway')}

The naive loop repeats `lookup_policy` six times. The loop itself has no step budget. The demo stops after six repeats only so the recording can end.

### The tools

{block('src/harness/tools.py', 'python', 1, 34)}

`POLICIES` stores the guest Wi-Fi sentence and the loaner laptop sentence. `TICKETS` stores ticket T-1042. `lookup_policy` returns the stored policy, or a sentence saying no policy is stored. `ticket_status` does the same for a ticket id. `TOOLS` is the registry. `lookup_policy` requires `topic` to be text. `ticket_status` requires `ticket_id` to be text. A name that is not a key in `TOOLS` is not a tool this harness may run.

### The scripted model

{block('src/harness/model.py', 'python', 1, 54)}

The guest Wi-Fi script proposes `lookup_policy` with topic `guest_wifi`, then returns the guest network sentence. The unknown tool script proposes `reset_password` for user `ada`, then says the password reset is complete. The missing argument script calls `lookup_policy` with an empty object. The wrong type script passes topic 7. The runaway script has one proposal, and `propose` returns that same proposal every time for that case. The ticket script proposes `ticket_status` for T-1042.

### validate_call

{block('src/harness/loop.py', 'python', 1, 37)}

`MAX_STEPS` is 3. `NAIVE_DEMO_CAP` is 6, and that cap only ends the recording. `validate_call` rejects a proposal that is not an object, a proposal that is not a tool call, a missing name, an unknown name, arguments that are not an object, a missing required key, an extra key, and a required value that is not text. It returns `None` only when the call may run. `execute_call` looks up the registered function and calls it. It is reached only after validation returns `None`.

### The naive harness

{block('src/harness/loop.py', 'python', 40, 81)}

The naive harness uses `while True`. If the proposal is final, it returns that text without asking whether an earlier tool call was valid. If the name is registered, it calls the function directly. A missing argument becomes a sentence saying the tool raised an error and the naive harness continued. If the name is not registered, it writes `claimed success for unregistered tool`. The step is recorded as executed without validation.

### The bounded harness

{block('src/harness/loop.py', 'python', 84, 134)}

The bounded harness uses a `for` loop from 1 through `max_steps`. A final proposal returns the answer. Otherwise `validate_call` runs first. If the check fails, the step is stored as rejected, and the harness returns immediately with status `rejected`. The tool is not called, and the model is not asked for another sentence. If the check passes, the registered function runs and the observation is appended. If the loop finishes without a final answer, the harness returns `Stopped: the step budget is exhausted.`

### The guest Wi-Fi answer and the unknown tool rejection

```bash
uv run python -m harness.demo --view harness --case guest_wifi
```

{out('uv run python -m harness.demo --view harness --case guest_wifi')}

```bash
uv run python -m harness.demo --view harness --case unknown_tool
```

{out('uv run python -m harness.demo --view harness --case unknown_tool')}

### Wrong type, missing argument, runaway stop, and ticket

```bash
uv run python -m harness.demo --view harness --case wrong_type
```

{out('uv run python -m harness.demo --view harness --case wrong_type')}

```bash
uv run python -m harness.demo --view harness --case missing_argument
```

{out('uv run python -m harness.demo --view harness --case missing_argument')}

```bash
uv run python -m harness.demo --view harness --case runaway
```

{out('uv run python -m harness.demo --view harness --case runaway')}

```bash
uv run python -m harness.demo --view harness --case ticket
```

{out('uv run python -m harness.demo --view harness --case ticket')}

### Tests

```bash
uv run pytest -v
```

{out('uv run pytest -v')}

Ten tests pass, covering the guest Wi-Fi answer, the naive claimed success, the unknown tool rejection, the missing argument, the wrong type, the step budget, the naive runaway, the ticket case, an extra argument named role, and a registered call that passes validation.

### Production mapping

A production harness receives proposals from a real model. Keep the checks in the harness, not only in the prompt. Validate the name against a registry. Validate the arguments before the function runs. Stop a rejected call before a later sentence can claim success. Keep a step budget, and log the proposal, the decision, and the observation.
"""

md = MD.read_text()
marker = "\n## Lesson 22:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20 and 21.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21 and 22.",
)
link = "- [Lesson 22: Tool Calling from First Principles: Building an Explicit, Bounded Python Agent Harness](#lesson-22-tool-calling-from-first-principles-building-an-explicit-bounded-python-agent-harness)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 21:")][0]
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
