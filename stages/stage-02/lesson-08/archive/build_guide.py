#!/usr/bin/env python3
"""Append Lesson 8 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-02/lesson-08"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson08")

def block(rel, lang, start=None, end=None):
    lines = (LAB / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=LAB, text=True, capture_output=True)
    return "```text\n" + (res.stdout + res.stderr).rstrip() + "\n```"

section = f"""
## Lesson 8: Handling Refusals, Truncation, Validation Retries & Separating Valid JSON from True Content

Folder: `stages/stage-02/lesson-08/`

Lesson 7 checked the shape of an answer. This lesson checks why the model stopped, and whether a citation that passed the schema is actually in the source. A naive handler retries a refusal as if it were bad JSON, and it accepts well-formed JSON whose quote does not match the source span. The classified loop stops on a refusal, retries truncation and validation failures, checks the citation against the source, and never uses more than three attempts.

### Setup

```bash
cd stages/stage-02/lesson-08
uv sync
```

### Failure first: the naive handler

{block('naive/naive_handler.py', 'python', 1, 24)}

The naive handler tries `json.loads` and retries anything that is not JSON. It does not read `finish_reason` before retrying. If the object has `text` or `answer`, it accepts the reply.

```bash
uv run python naive/naive_handler.py --case refusal.json
```

{out('uv run python naive/naive_handler.py --case refusal.json')}

Attempt 1 has `finish_reason=refusal`. The handler prints `NAIVE: not JSON, retry the same way`. Attempt 2 is accepted. The refusal was treated as a parse error.

```bash
uv run python naive/naive_handler.py --case well_formed_wrong.json
```

{out('uv run python naive/naive_handler.py --case well_formed_wrong.json')}

The JSON parses and has text, so the naive handler accepts advice to delete the device certificate. The source policy says not to delete the device certificate unless support asks.

### Refusal and truncation

{block('src/helpdesk_retries/loop.py', 'python', 59, 80)}

Line 71 returns `refused` when `finish_reason` is `refusal`, so the next reply is not read. Line 75 logs a truncated reply when `finish_reason` is `length`, and retries while attempts remain.

### Parse errors and validation retries

{block('src/helpdesk_retries/loop.py', 'python', 82, 98)}

A JSON decode error is retried with the parse error. A Pydantic validation error is retried with the validation errors. Both retries stop at the attempt limit.

### Content check

{block('src/helpdesk_retries/loop.py', 'python', 29, 48)}

After the schema passes, each citation is checked against the named source. The slice from `start` to `end` must equal the quote. A valid citation object can still fail this check.

### Classified demos

```bash
uv run python -m helpdesk_retries.demo --case refusal.json
uv run python -m helpdesk_retries.demo --case truncated_then_valid.json
uv run python -m helpdesk_retries.demo --case invalid_then_valid.json
uv run python -m helpdesk_retries.demo --case well_formed_wrong.json
uv run python -m helpdesk_retries.demo --case wrong_then_true.json
uv run python -m helpdesk_retries.demo --case always_invalid.json
uv run python -m helpdesk_retries.demo --case valid_true.json
uv run pytest -v
```

{out('uv run python -m helpdesk_retries.demo --case refusal.json')}

{out('uv run python -m helpdesk_retries.demo --case truncated_then_valid.json')}

{out('uv run python -m helpdesk_retries.demo --case invalid_then_valid.json')}

{out('uv run python -m helpdesk_retries.demo --case well_formed_wrong.json')}

{out('uv run python -m helpdesk_retries.demo --case wrong_then_true.json')}

{out('uv run python -m helpdesk_retries.demo --case always_invalid.json')}

{out('uv run python -m helpdesk_retries.demo --case valid_true.json')}

{out('uv run pytest -v')}

### Naive handler vs. classified loop

| Reply | Naive handler | Classified loop |
|---|---|---|
| Refusal | Retries it as not JSON | Returns `refused` after 1 attempt |
| Truncated, `finish_reason=length` | Retries it as not JSON | Logs `TRUNCATED` and retries for complete JSON |
| Schema failure | Depends on whether JSON parses | Retries with the validation errors |
| Valid JSON, wrong citation | Accepts it | `SCHEMA PASSED, CONTENT REJECTED` |
| Repeated schema failure | No content distinction | Gives up at 3 attempts |
"""

md = MD.read_text()
if "\n## Lesson 8: Handling Refusals" in md:
    md = md[:md.index("\n## Lesson 8: Handling Refusals")]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6 and 7.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7 and 8.",
)
link = "- [Lesson 8: Handling Refusals, Truncation, Validation Retries & Separating Valid JSON from True Content](#lesson-8-handling-refusals-truncation-validation-retries--separating-valid-json-from-true-content)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 7:")][0]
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
