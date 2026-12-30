#!/usr/bin/env python3
"""Append Lesson 27 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-07/lesson-27"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson27")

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
## Lesson 27: Type-Safe Agents with PydanticAI 2.x: Typed Agents, Dependency Injection & Structured Results

Folder: `stages/stage-07/lesson-27/`

This lesson opens Stage 7. Stage 6 ended with loop guards around a custom harness and an MCP client. Those guards decide whether a tool call may run. They do not decide what shape the final answer must have. Lesson 27 uses PydanticAI 2.85.0 so a typed agent declares its dependencies and returns a structured result.

A naive agent returns one sentence. Splitting that sentence on a vertical bar expects topic, answer, and source. The split finds 1 part, and the naive parse fails.

The lab stays offline. `FunctionModel` scripts the tool call and the structured result. `TestModel` is also offline, but it fills structured fields with the placeholder `a`. The provider name `openai:gpt-4.1` is recorded and is not called. A live run would pass that name to `Agent` and set `OPENAI_API_KEY`.

### Setup

```bash
cd stages/stage-07/lesson-27
uv sync
uv run python -m helpdesk_agent.demo --case version
```

{out('uv run python -m helpdesk_agent.demo --case version')}

### Failure first: the naive string parse

```bash
uv run python -m helpdesk_agent.demo --case naive
```

{out('uv run python -m helpdesk_agent.demo --case naive')}

The naive output type is `str`. The raw sentence has no vertical bar, so `SPLIT PARTS` is 1 and the naive parse fails.

### Dependencies

{block('src/helpdesk_agent/deps.py', 'python')}

`HelpDeskDeps` is frozen. It stores `desk_name` and `knowledge`. `FRONT_DESK` answers guest with the visitor sentence. `NIGHT_DESK` answers guest with the after-hours escort sentence. The desk is injected, so the same topic can have two answers.

### Structured result

{block('src/helpdesk_agent/models.py', 'python')}

`DeskAnswer` requires `topic`, `answer`, and `source`. A result that omits `source` is not a `DeskAnswer`.

### Typed agent

{block('src/helpdesk_agent/agent.py', 'python')}

Line 8 stores `PROVIDER_MODEL = "openai:gpt-4.1"`. Line 10 creates the agent without passing that provider, so construction does not contact a model service. Line 11 sets `deps_type=HelpDeskDeps`. Line 12 sets `output_type=DeskAnswer`. Lines 22 through 24 add dynamic instructions from the injected desk name. Lines 27 through 30 define `lookup_article`, which reads `ctx.deps.knowledge` instead of a global desk.

### Scripted FunctionModel

{block('src/helpdesk_agent/demo.py', 'python', 22, 53)}

The first turn calls `lookup_article`. The second turn calls the output tool, named `final_result`, with topic, answer, and source. `naive_prose` returns the guest sentence as text. `missing_source` omits `source`.

### Typed result, injected night desk, rejected result, TestModel, provider, and tests

```bash
uv run python -m helpdesk_agent.demo --case typed
uv run python -m helpdesk_agent.demo --case night
uv run python -m helpdesk_agent.demo --case invalid
uv run python -m helpdesk_agent.demo --case testmodel
uv run python -m helpdesk_agent.demo --case provider
uv run pytest -v
```

{out('uv run python -m helpdesk_agent.demo --case typed')}

{out('uv run python -m helpdesk_agent.demo --case night')}

{out('uv run python -m helpdesk_agent.demo --case invalid')}

{out('uv run python -m helpdesk_agent.demo --case testmodel')}

{out('uv run python -m helpdesk_agent.demo --case provider')}

{out('uv run pytest -v')}

The typed front desk returns `DeskAnswer` with topic `guest`, the visitor sentence, and source `front-desk`. Requests is 2. Tool calls is 1.

The night case runs the same agent twice. The front desk stays `front-desk`. The night desk returns the after-hours answer and source `night-desk`. `desk changed` is yes.

The invalid case is rejected. The error is `OutputRetriesExceeded`, and validation says `source Field required`.

TestModel returns topic, answer, and source equal to `a`. Those are placeholders, not the guest article.

The provider case prints `openai:gpt-4.1` and says the provider was not called.

Seven tests pass.

### Production mapping

Keep the output model strict, and treat a validation failure as a failed run. Inject the knowledge base and desk name at the boundary so tests can swap them. Use FunctionModel when a test must check the actual answer. A live provider needs credentials, timeouts, and a cost limit. Structured output makes the result checkable. It does not make the model's facts true.
"""

md = MD.read_text()
if "## Lesson 27:" in md:
    start = md.index("## Lesson 27:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25 and 26."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26 and 27."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 27: Type-Safe Agents with PydanticAI 2.x: Typed Agents, Dependency Injection & Structured Results](#lesson-27-type-safe-agents-with-pydanticai-2x-typed-agents-dependency-injection--structured-results)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 26:")][0]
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
