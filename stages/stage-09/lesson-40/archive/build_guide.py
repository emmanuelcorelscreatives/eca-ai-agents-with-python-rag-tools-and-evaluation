#!/usr/bin/env python3
"""Append Lesson 40 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-09/lesson-40"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson40")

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
## Lesson 40: OpenTelemetry GenAI Tracing & PII-Safe Sanitized Logs

Folder: `stages/stage-09/lesson-40/`

This lesson continues Stage 9. Lesson 39 scored the trajectory: tool choice, arguments, and plan adherence. Lesson 40 records one agent run as OpenTelemetry GenAI spans, and it removes personal data from the log and from the stored span attributes.

The lab is local, deterministic, and offline. It uses the OpenTelemetry SDK 1.46.2 and an in-memory span exporter, so no collector is required.

### The request and the logs

```bash
cd stages/stage-09/lesson-40
uv sync
uv run python -m trace_lab.demo --case request
uv run python -m trace_lab.demo --case logs
```

{out('uv run python -m trace_lab.demo --case request')}

The user message asks for a refund for order A-1042. It also includes ada.lovelace@example.com, +234 801 234 5678, and 4111 1111 1111 1111.

{out('uv run python -m trace_lab.demo --case logs')}

The naive log keeps the email, the phone number, and the card number. The sanitized log replaces them with [REDACTED_EMAIL], [REDACTED_PHONE], and [REDACTED_CARD], and it keeps order A-1042.

### The sanitizer, line by line

{block('src/trace_lab/sanitize.py', 'python')}

Line 7 builds the email pattern. Line 8 builds the phone pattern, which requires a leading plus sign. Line 9 builds the card pattern, which matches 13 to 19 digits with optional spaces or dashes. Line 13 replaces emails. Lines 14 and 15 explain why phones are replaced before cards: a long phone number can otherwise look like a card number. Line 16 replaces phones. Line 17 replaces cards. Line 18 returns the cleaned text. Order A-1042 is unchanged.

### The traced agent spans, line by line

{block('src/trace_lab/tracing.py', 'python', 25, 90)}

Lines 25 through 39 copy a finished span into a record. If sanitize is true, each string attribute passes through sanitize_text. Line 44 creates an in-memory span exporter. Line 45 creates the tracer provider for service refund-agent. Line 46 exports each span when it ends. Line 49 starts the parent span invoke_agent refund-agent. Lines 50 through 53 set gen_ai.operation.name, gen_ai.agent.name, gen_ai.conversation.id, and gen_ai.provider.name. Line 55 starts the chat child span. Line 59 stores the user message in gen_ai.input.messages, which is where personal data can leak. Lines 61 through 65 record execute_tool lookup_order. Lines 67 through 74 record execute_tool check_refund_policy. Line 76 converts the finished spans and sanitizes them when requested. Line 85 writes the naive log. Line 89 writes the sanitized log.

### Raw trace and sanitized trace

```bash
uv run python -m trace_lab.demo --case raw-trace
uv run python -m trace_lab.demo --case sanitized-trace
```

{out('uv run python -m trace_lab.demo --case raw-trace')}

The raw trace has 4 spans. The chat span still contains the email, the phone number, and the card number. The parent span is printed last because child spans finish first. Its parent is none.

{out('uv run python -m trace_lab.demo --case sanitized-trace')}

The sanitized trace still has 4 spans. The chat input is redacted. The tool names lookup_order and check_refund_policy stay. The agent span still has no parent.

### Pytest locks

```bash
uv run pytest -q
```

{out('uv run pytest -q')}

Six tests passed.

{block('tests/test_trace_lab.py', 'python')}

The tests lock the personal data in the request, the naive log, the sanitized log, the parent and child spans with one shared trace id, the raw chat input, and the sanitized chat input that still keeps both tool names.

### Production mapping

A trace ties the chat and the tool calls to one agent run, and it can copy the user message into gen_ai.input.messages. Sanitize before the log is written and before the exported span is stored. These patterns do not find every kind of personal data. A name, a street address, or a phone number without a plus sign can pass through.
"""

md = MD.read_text()
if "## Lesson 40:" in md:
    start = md.index("## Lesson 40:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38 and 39."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39 and 40."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 40: OpenTelemetry GenAI Tracing & PII-Safe Sanitized Logs](#lesson-40-opentelemetry-genai-tracing--pii-safe-sanitized-logs)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 39:")][0]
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
