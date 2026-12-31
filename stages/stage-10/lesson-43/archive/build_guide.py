#!/usr/bin/env python3
"""Append Lesson 43 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-10/lesson-43"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson43")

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
## Lesson 43: Packaging the Agent Behind a Typed FastAPI Streaming Service with Health Checks

Folder: `stages/stage-10/lesson-43/`

This lesson opens Stage 10, Restricted Pilot Deployment & End-to-End Capstone. Lesson 42 finished Stage 9 by blocking a prompt regression. Lesson 43 puts the refund agent behind a typed FastAPI service, adds a health check, and streams the answer in chunks.

The lab is local and deterministic. The demo calls the app through the FastAPI test client, so the request reaches the route without opening a network port.

### The script is not a service

```bash
cd stages/stage-10/lesson-43
uv sync
uv run python -m pilot_api.naive
uv run python -m pilot_api.demo --case health
```

{out('uv run python -m pilot_api.naive')}

The script prints no, the window is 30 days, but health check, typed request, and streaming are none.

{out('uv run python -m pilot_api.demo --case health')}

GET /health returns status 200, status ok, and service refund-agent.

### Typed models, line by line

{block('src/pilot_api/schemas.py', 'python')}

Line 8 defines AskRequest. Line 9 declares question as a string, and Field(min_length=1) rejects an empty question. Line 12 defines AskResponse. Line 13 declares answer. Line 14 declares source. Line 17 defines HealthResponse. Line 18 declares status. Line 19 declares service.

### FastAPI routes, line by line

{block('src/pilot_api/app.py', 'python')}

Line 11 creates the app. Line 14 marks GET /health and sets the response model to HealthResponse. Line 16 returns status ok and service refund-agent. Line 19 marks POST /ask and sets the response model to AskResponse. Line 20 receives body as AskRequest. Line 21 returns the answer and source refund-agent. Line 24 marks POST /ask/stream. Line 27 loops over the words of the answer. Line 28 yields each word followed by a space. Line 30 returns a StreamingResponse with media type text/plain.

### Validation, typed ask, and streaming

```bash
uv run python -m pilot_api.demo --case invalid
uv run python -m pilot_api.demo --case ask
uv run python -m pilot_api.demo --case stream
```

{out('uv run python -m pilot_api.demo --case invalid')}

An empty question returns status 422, string_too_short.

{out('uv run python -m pilot_api.demo --case ask')}

The typed ask returns status 200, answer no, the window is 30 days, and source refund-agent.

{out('uv run python -m pilot_api.demo --case stream')}

The stream returns six chunks. Joined together, they equal no, the window is 30 days.

### The refund answer, line by line

{block('src/pilot_api/agent.py', 'python')}

Line 6 defines answer. Line 8 checks whether 45 is in the question. Line 9 returns no, the window is 30 days. Line 10 returns yes, within 30 days. Line 13 defines answer_words. Line 14 splits the answer into words.

### Pytest locks

```bash
uv run pytest -q
```

{out('uv run pytest -q')}

{block('tests/test_pilot_api.py', 'python')}

Six tests passed. They lock the health check, the empty-question rejection, the typed answer, the streamed chunks, the missing-question rejection, and the in-window yes answer.

### Production mapping

A script can print the right answer and still be a poor service. A caller needs a health check, a typed request, and a response shape it can trust. Streaming lets the caller start reading before the whole answer is ready. This lab calls the routes in process. A real pilot would run the app with uvicorn and keep the streamed text equal to the typed answer.
"""

md = MD.read_text()
if "## Lesson 43:" in md:
    start = md.index("## Lesson 43:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41 and 42."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42 and 43."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 43: Packaging the Agent Behind a Typed FastAPI Streaming Service with Health Checks](#lesson-43-packaging-the-agent-behind-a-typed-fastapi-streaming-service-with-health-checks)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 42:")][0]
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
