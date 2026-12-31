#!/usr/bin/env python3
"""Append Lesson 44 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-10/lesson-44"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson44")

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
## Lesson 44: Rate Limits, Circuit Breakers & Graceful Degradation

Folder: `stages/stage-10/lesson-44/`

Lesson 43 packaged the refund agent behind a typed FastAPI streaming service. This lesson adds runtime protection around model calls: a per-tenant token bucket, a circuit breaker with closed, open, and half-open states, retries with backoff and jitter, and a fallback response inside the FastAPI service.

Lesson 42 blocked a regression in continuous integration and returned a cached answer during an outage. This lesson is different. It protects live requests while the service is running.

The lab is local and deterministic. A manual clock controls refill and cooldown. The demo calls the app through the FastAPI test client.

### The unprotected burst

```bash
cd stages/stage-10/lesson-44
uv sync
uv run python -m pilot_guard.naive
```

{out('uv run python -m pilot_guard.naive')}

Four requests return status 200. Rate limit, circuit breaker, and fallback are none.

### Token bucket, line by line

{block('src/pilot_guard/limiter.py', 'python')}

Line 8 defines TokenBucket. Line 13 starts the bucket full. Line 16 defines allow. Line 18 measures elapsed time. Line 19 adds refilled tokens without exceeding capacity. Line 21 checks for at least one token. Line 22 spends one token. Line 23 returns true. Line 24 returns false when the bucket is empty. Line 27 defines TenantLimiter. Line 32 stores one bucket per tenant. Line 35 looks up that tenant's bucket. Line 37 creates a bucket the first time a tenant appears. Line 39 asks that bucket whether the request may proceed.

### Circuit breaker, line by line

{block('src/pilot_guard/breaker.py', 'python')}

Line 13 starts the circuit closed. Line 18 defines before_call. Line 19 checks whether the state is open. Line 20 compares the clock with the time the circuit opened. Line 21 moves the state to half-open after the cooldown. Line 23 returns probe. Line 25 returns blocked before the cooldown ends. Line 29 defines record_success. Line 31 closes the circuit. Line 33 defines record_failure. Lines 35 and 36 reopen the circuit after a failed half-open probe. Line 38 adds one failure. Lines 40 and 41 open the circuit after two failures.

### Retries, backoff, and jitter, line by line

{block('src/pilot_guard/retry.py', 'python')}

Line 5 stores jitter values 0.05 and 0.03. Line 14 defines backoff_delay. Line 16 returns base times two to the retry index, plus jitter. The first retry is 0.25. The second retry is 0.43. Line 19 defines call_with_retry with three attempts. Line 24 returns when the call succeeds. Line 28 records the delay. Line 29 raises after the last attempt and keeps the planned delays. The lab records the delays and does not sleep.

### Protected ask route, line by line

{block('src/pilot_guard/app.py', 'python', 32, 78)}

Line 39 asks the tenant limiter whether this tenant still has a token. Line 41 returns status 429 when it does not. Line 51 asks the circuit breaker what to do. Line 52 checks for blocked. Lines 54 and 55 return please try again shortly with source fallback and attempts 0. Line 61 calls the model through the retry helper. Line 63 records a failure after retries are exhausted. Lines 65 and 66 return the fallback. Line 71 records success. Line 74 returns the model answer with source refund-agent.

### Rate limit, tenant isolation, breaker, and retry

```bash
uv run python -m pilot_guard.demo --case rate
uv run python -m pilot_guard.demo --case tenant
uv run python -m pilot_guard.demo --case breaker
uv run python -m pilot_guard.demo --case halfopen
uv run python -m pilot_guard.demo --case retry
```

{out('uv run python -m pilot_guard.demo --case rate')}

Alpha request 3 returns status 429.

{out('uv run python -m pilot_guard.demo --case tenant')}

Beta request 1 returns status 200 after alpha is limited.

{out('uv run python -m pilot_guard.demo --case breaker')}

Two failed requests open the circuit. The blocked request returns the fallback with attempts 0.

{out('uv run python -m pilot_guard.demo --case halfopen')}

After the cooldown, the probe decision is probe, and the circuit closes.

{out('uv run python -m pilot_guard.demo --case retry')}

The flaky request succeeds on attempt 2 after a delay of 0.25.

### Pytest locks

```bash
uv run pytest -q
```

{out('uv run pytest -q')}

{block('tests/test_pilot_guard.py', 'python')}

Six tests passed. They lock the rate limit, the separate tenant bucket, the open circuit, the half-open probe, the flaky retry, and the recorded backoff delays.

### Production mapping

A real pilot uses the real clock, and jitter should vary so clients do not retry together. Per-tenant limits need a trusted tenant identity. The fallback should be safe to show and should not pretend the model answered. An open circuit stops repeated calls during an outage.
"""

md = MD.read_text()
if "## Lesson 44:" in md:
    start = md.index("## Lesson 44:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42 and 43."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43 and 44."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 44: Rate Limits, Circuit Breakers & Graceful Degradation](#lesson-44-rate-limits-circuit-breakers--graceful-degradation)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 43:")][0]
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
