#!/usr/bin/env python3
"""Append Lesson 7 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-02/lesson-07"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson07")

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
## Lesson 7: Strict Structured Outputs with Pydantic v2: Designing Answer, Citation & Ticket Schemas

Folder: `stages/stage-02/lesson-07/`

Lesson 6 made the test double repeatable with replay fixtures. This lesson checks the shape of the model output. A loose parser can accept JSON that has an answer-like field even when the citation is missing, the confidence is a word, or an extra field was added. Pydantic v2 models reject those replies and report the field path.

### Commands

```bash
cd stages/stage-02/lesson-07
uv sync --locked
uv run python naive/loose_parser.py samples/loose_missing_citation.json
nl -ba naive/loose_parser.py | sed -n '1,24p'
nl -ba src/helpdesk_schemas/models.py | sed -n '1,28p'
nl -ba src/helpdesk_schemas/models.py | sed -n '29,52p'
nl -ba src/helpdesk_schemas/models.py | sed -n '44,66p'
uv run python -m helpdesk_schemas.demo --answer valid_answer.json
uv run python -m helpdesk_schemas.demo --answer missing_citation.json
uv run python -m helpdesk_schemas.demo --answer bad_confidence.json
uv run python -m helpdesk_schemas.demo --answer extra_field.json
uv run python -m helpdesk_schemas.demo --ticket valid_ticket.json
uv run python -m helpdesk_schemas.demo --ticket bad_ticket.json
uv run python -m pytest -v
```

### Failure first: naive/loose_parser.py

{block('naive/loose_parser.py', 'python')}

`loose_parse` only checks that the text is a JSON object with an `answer` or `text` key. It does not check citations, confidence type, or extra fields.

{out('uv run python naive/loose_parser.py samples/loose_missing_citation.json')}

### models.py, line by line

{block('src/helpdesk_schemas/models.py', 'python')}

- `extra="forbid"` rejects unexpected keys instead of ignoring them.
- `Citation` requires a source id, a quote, and a span. The model validator requires `end` to be greater than `start`.
- `Answer.citations` is a list of `Citation`, so a bad span fails the whole answer.
- `confidence` must be a number from 0 to 1. The word `high` is rejected.
- A grounded answer needs at least one citation. An abstention must not cite a source.
- `Ticket.ticket_id` must match `HD-` plus four digits. Category and priority are closed enums. Summary length is 8 to 160. `answer` is a nested `Answer`.

### Answer validation

{out('uv run python -m helpdesk_schemas.demo --answer valid_answer.json')}

{out('uv run python -m helpdesk_schemas.demo --answer missing_citation.json')}

{out('uv run python -m helpdesk_schemas.demo --answer bad_confidence.json')}

{out('uv run python -m helpdesk_schemas.demo --answer extra_field.json')}

### Ticket validation

{out('uv run python -m helpdesk_schemas.demo --ticket valid_ticket.json')}

{out('uv run python -m helpdesk_schemas.demo --ticket bad_ticket.json')}

The bad ticket reports three errors together: the id pattern, the priority enum, and the short summary.

### pytest

{block('tests/test_schemas.py', 'python')}

{out('uv run python -m pytest -v')}

### Loose parser vs. schema

| Concern | Loose parser | Pydantic schema |
|---|---|---|
| JSON syntax | Checked | Checked |
| Missing citation | Accepted | Rejected for a grounded answer |
| Confidence word | Accepted | Rejected, must be a number from 0 to 1 |
| Extra field | Accepted | Rejected by `extra="forbid"` |
| Ticket id and priority | Not checked | Pattern and enum |
"""

md = MD.read_text()
if "\n## Lesson 7: Strict Structured Outputs" in md:
    md = md[:md.index("\n## Lesson 7: Strict Structured Outputs")]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5 and 6.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6 and 7.",
)
link = "- [Lesson 7: Strict Structured Outputs with Pydantic v2: Designing Answer, Citation & Ticket Schemas](#lesson-7-strict-structured-outputs-with-pydantic-v2-designing-answer-citation--ticket-schemas)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 6:")][0]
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
