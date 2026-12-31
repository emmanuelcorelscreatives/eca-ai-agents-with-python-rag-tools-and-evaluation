#!/usr/bin/env python3
"""Append Lesson 42 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-09/lesson-42"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson42")

def block(rel, lang, start=None, end=None):
    lines = (LAB / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=LAB, text=True, capture_output=True, env={**os.environ, "UV_LINK_MODE": "copy", "UV_NO_PROGRESS": "1"})
    text = (res.stdout + res.stderr).rstrip()
    if "--case gate" in cmd or "--case outage" in cmd:
        text += f"\nEXIT:{res.returncode}"
    return "```text\n" + text + "\n```"

section = f"""
## Lesson 42: CI Quality Gates, Prompt/Model A/B Regression Testing & Graceful Degradation Under API Outages

Folder: `stages/stage-09/lesson-42/`

This lesson finishes Stage 9. Lesson 41 checked latency and token cost budgets. Lesson 42 compares prompt A with prompt B, blocks the candidate when it regresses, and returns a cached answer when the primary model API is unavailable.

The lab is local, deterministic, and offline. The answers are recorded. No model API is called.

### Baseline and candidate

```bash
cd stages/stage-09/lesson-42
uv sync
uv run python -m gate_lab.demo --case baseline
uv run python -m gate_lab.demo --case candidate
```

{out('uv run python -m gate_lab.demo --case baseline')}

Prompt A passed 4 of 4 and scored 1.00.

{out('uv run python -m gate_lab.demo --case candidate')}

Prompt B passed 3 of 4 and scored 0.75. Late refund fails, with the answer yes, a refund is still allowed.

### Scoring a prompt, line by line

{block('src/gate_lab/score.py', 'python')}

Line 11 defines load_cases, which reads data/eval_cases.json. Line 15 defines normalize. Line 16 lowercases the text and collapses repeated spaces. Line 19 defines score_variant. Line 23 reads the variant answer for that case id. Line 24 marks the case correct only when the normalized answer equals the normalized expected answer. Line 25 adds 1 when the case passed. Line 37 rounds the score to 2 decimal places.

### The regression gate, line by line

{block('src/gate_lab/gate.py', 'python')}

Line 8 defines compare. Line 10 scores the baseline. Line 11 scores the candidate. Line 14 checks whether the baseline passed and the candidate failed. Line 15 adds that case id to the regressions. Line 16 sets blocked when the candidate score is lower than the baseline score. Line 22 sets the exit code to 1 when blocked is true, and to 0 otherwise.

### Compare and the CI gate

```bash
uv run python -m gate_lab.demo --case compare
uv run python -m gate_lab.demo --case gate; echo EXIT:$?
```

{out('uv run python -m gate_lab.demo --case compare')}

{out('uv run python -m gate_lab.demo --case gate')}

The regression is late-refund. The CI gate prints FAIL and exits with code 1.

### API outage and the cached fallback, line by line

{block('src/gate_lab/fallback.py', 'python')}

Line 6 defines ApiOutage. Line 11 checks the outage flag. Line 12 raises ApiOutage. Line 16 defines answer_with_fallback. Line 20 catches ApiOutage. Line 22 returns status failed if there is no cached answer. Line 23 returns status degraded, source cache, and the cached answer.

```bash
uv run python -m gate_lab.demo --case outage; echo EXIT:$?
uv run python -m gate_lab.demo --case fallback
```

{out('uv run python -m gate_lab.demo --case outage')}

{out('uv run python -m gate_lab.demo --case fallback')}

Without a fallback, the outage exits with code 1. With the fallback, the status is degraded, the source is cache, and the answer is yes, within 30 days.

### Pytest locks

```bash
uv run pytest -q
```

{out('uv run pytest -q')}

{block('tests/test_gate_lab.py', 'python')}

Six tests passed. They lock the baseline score of 1.0, the candidate score of 0.75, the late-refund regression, the exit code 1, equal scores that do not block, the outage error, and the cached fallback.

### Stage 9 mini-challenge

The challenge is in `challenge/README.md`, and the solution is in `solution/README.md`. Add a damaged-item case that prompt B answers incorrectly, and confirm that the gate still fails.

### Production mapping

A candidate can keep most answers correct and still regress one important case. Compare the candidate with the baseline on the same cases, and block the change when the score drops. A fallback keeps a cached answer available during an outage, but that answer is degraded.
"""

md = MD.read_text()
if "## Lesson 42:" in md:
    start = md.index("## Lesson 42:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40 and 41."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41 and 42."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 42: CI Quality Gates, Prompt/Model A/B Regression Testing & Graceful Degradation Under API Outages](#lesson-42-ci-quality-gates-promptmodel-ab-regression-testing--graceful-degradation-under-api-outages)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 41:")][0]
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
