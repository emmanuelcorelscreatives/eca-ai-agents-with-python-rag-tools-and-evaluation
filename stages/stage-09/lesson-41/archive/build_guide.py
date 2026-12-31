#!/usr/bin/env python3
"""Append Lesson 41 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-09/lesson-41"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson41")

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
## Lesson 41: Latency & Token Cost Budgets and Prompt Caching

Folder: `stages/stage-09/lesson-41/`

This lesson continues Stage 9. Lesson 40 recorded one agent run as OpenTelemetry GenAI spans and removed personal data from the logs. Lesson 41 checks whether a recorded run stayed inside a latency budget and inside a token cost budget, and it shows a local prompt cache keyed by the shared prefix.

The lab is local, deterministic, and offline. The token counts, latencies, and rates are fixed lab values, so the report stays repeatable. No model API is called.

### The recorded runs

```bash
cd stages/stage-09/lesson-41
uv sync
uv run python -m budget_lab.demo --case runs
```

{out('uv run python -m budget_lab.demo --case runs')}

The latency budget is 1200 milliseconds. The cost budget is 0.002000 dollars. The lab rates are 0.50 dollars per million input tokens, 0.10 dollars per million cached input tokens, and 1.50 dollars per million output tokens.

- Cold takes 980 milliseconds, with 1800 input tokens, 0 cached tokens, and 120 output tokens.
- Warm takes 420 milliseconds, with 1800 input tokens, 1500 cached tokens, and 110 output tokens.
- Slow takes 1650 milliseconds, with 1800 input tokens, 0 cached tokens, and 140 output tokens.
- Expensive takes 1100 milliseconds, with 6000 input tokens, 0 cached tokens, and 800 output tokens.

### The cost formula and the budget checks, line by line

{block('src/budget_lab/report.py', 'python', 13, 49)}

Line 13 defines load_budget, which reads data/budget.json. Line 17 defines run_cost. Line 18 reads the cached tokens. Line 19 subtracts the cached tokens from the input tokens, so the uncached input is what remains. Lines 20 through 24 add three charges. The uncached input is divided by one million and multiplied by the input rate. The cached tokens are divided by one million and multiplied by the cached input rate. The output tokens are divided by one million and multiplied by the output rate. Line 25 rounds the cost to 6 decimal places. Line 28 defines score_run. Line 29 computes the cost. Line 30 passes latency when the latency is less than or equal to the latency budget. Line 31 passes cost when the cost is less than or equal to the cost budget. Line 43 sets within_budget only when latency_pass and cost_pass are both true. Line 47 defines score_all, which scores every recorded run.

### The prompt cache, line by line

{block('src/budget_lab/cache.py', 'python')}

Line 8 defines the class PromptCache. Line 10 creates an empty store. Line 12 defines key_for. Line 13 hashes the prefix with SHA-256 and returns the hex digest. The same prefix always gets the same key. A changed prefix gets a different key. Line 15 defines lookup. Line 16 returns true only when that key is already in the store. Line 18 defines store. Line 19 builds the key. Line 20 saves the prefix under that key. Line 21 returns the key.

{block('src/budget_lab/report.py', 'python', 52, 66)}

Line 56 looks up the prefix before it is stored, so the first lookup misses. Line 57 stores the prefix. Line 58 looks up the same prefix again, so the second lookup hits. Line 59 looks up the prefix plus different policy text, and that changed prefix misses, because its hash is different.

### The budget report

```bash
uv run python -m budget_lab.demo --case report
```

{out('uv run python -m budget_lab.demo --case report')}

Cold costs 0.001080 dollars and stays within both budgets. Warm costs 0.000465 dollars and stays within both budgets. Slow takes 1650 milliseconds, so latency fails, while its cost of 0.001110 dollars still passes. Expensive finishes in 1100 milliseconds, so latency passes, while its cost of 0.004200 dollars fails. Cache savings are 0.000615 dollars, the cold cost minus the warm cost.

### The prompt cache lookups

```bash
uv run python -m budget_lab.demo --case cache
```

{out('uv run python -m budget_lab.demo --case cache')}

The cache key starts with d82eaa5fa10f5004. The first lookup misses. The second lookup of the same prefix hits. A changed prefix misses. Caching helps only when the shared prefix is the same.

### Pytest locks

```bash
uv run pytest -q
```

{out('uv run pytest -q')}

{block('tests/test_budget_lab.py', 'python')}

Six tests passed. They lock the four run ids and the two budgets, the cold cost of 0.001080, the warm cost of 0.000465, the slow latency failure, the expensive cost of 0.004200, the cache lookups, and the savings of 0.000615.

### Production mapping

A run can pass the cost budget and still miss the latency budget. A run can pass the latency budget and still miss the cost budget. Keep the two checks separate, and require both before you call the run within budget. Prompt caching lowers the price of the shared prefix only when the prefix matches. This lab uses fixed token counts, fixed latencies, and fixed lab rates. Measure the tokens and the latency you actually observe, and compare them with the budget you wrote down.
"""

md = MD.read_text()
if "## Lesson 41:" in md:
    start = md.index("## Lesson 41:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39 and 40."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40 and 41."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 41: Latency & Token Cost Budgets and Prompt Caching](#lesson-41-latency--token-cost-budgets-and-prompt-caching)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 40:")][0]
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
