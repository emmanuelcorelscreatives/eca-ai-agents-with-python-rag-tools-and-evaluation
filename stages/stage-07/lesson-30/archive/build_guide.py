#!/usr/bin/env python3
"""Append Lesson 30 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-07/lesson-30"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson30")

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
## Lesson 30: LangGraph SQLite/PostgreSQL Checkpointing & Crash Recovery

Folder: `stages/stage-07/lesson-30/`

This is the fourth lesson of Stage 7. Lesson 29 built a directed state graph for the help-desk flow and kept state in memory for one invoke. If the process stopped, the next invoke started over. Lesson 30 saves each step to SQLite and resumes the same thread after a simulated crash.

Without a checkpointer, the memory crash says `simulated crash after lookup`, the memory checkpoint says `No checkpointer set`, and the memory result says `crash left no saved thread`.

The lab keeps `langgraph==1.3.6` and installs `langgraph-checkpoint-sqlite==3.2.0`. It also installs `langgraph-checkpoint-postgres==3.3.1` so the production saver can be inspected. No PostgreSQL server is called.

### Setup

```bash
cd stages/stage-07/lesson-30
uv sync
uv run python -m helpdesk_checkpoint.demo --case version
```

{out('uv run python -m helpdesk_checkpoint.demo --case version')}

### Failure first: the in-memory crash

```bash
uv run python -m helpdesk_checkpoint.demo --case memory
```

{out('uv run python -m helpdesk_checkpoint.demo --case memory')}

The graph is compiled with no checkpointer. `HELPDESK_CRASH=1` makes the answer node raise after lookup. Lookup did run, but nothing durable recorded it.

### State, lookup, and the crash guard

{block('src/helpdesk_checkpoint/graph.py', 'python', 1, 32)}

Line 3 imports `os`, because the crash flag is an environment variable. Line 6 imports `END`, `START`, and `StateGraph`. Lines 11 through 16 define `HelpDeskState`. Lines 19 through 21 define `lookup`. Lines 24 through 27 define `route_after_lookup`. Lines 30 through 32 define `crash_if_requested`. Line 31 checks whether `HELPDESK_CRASH` equals `1`. Line 32 raises `RuntimeError`, `simulated crash after lookup`. The crash is a lab switch. It is not stored inside the state, so a later resume can turn it off.

### Answer, missing, and compile with a checkpointer

{block('src/helpdesk_checkpoint/graph.py', 'python', 33, 70)}

Line 36 calls `crash_if_requested` before the answer node writes its result. Line 45 does the same in the missing node. If the flag is on, the node stops before it records answer or missing. The lookup result is already checkpointed, because lookup finished in the previous step. Line 53 lets `build_graph` receive a checkpointer, and the default is `None`. That default is the in-memory failure. Line 66 returns `builder.compile(checkpointer=checkpointer)`. Lines 69 and 70 set the printer start state and the thread id `ticket-printer`.

### SQLite crash keeps the lookup checkpoint

```bash
uv run python -m helpdesk_checkpoint.demo --case crash
```

{out('uv run python -m helpdesk_checkpoint.demo --case crash')}

The demo opens `out/checkpoints.sqlite` with `SqliteSaver.from_conn_string` and invokes the printer start state with thread `ticket-printer`. After the crash, next is `answer` and the path is `lookup`. The lookup checkpoint survived the crash.

### Resume, history, and thread isolation

```bash
uv run python -m helpdesk_checkpoint.demo --case resume
uv run python -m helpdesk_checkpoint.demo --case history
```

{out('uv run python -m helpdesk_checkpoint.demo --case resume')}

{out('uv run python -m helpdesk_checkpoint.demo --case history')}

The resume opens the same SQLite file and thread `ticket-printer`. The crash flag is off. `invoke(None, THREAD)` continues at answer without repeating lookup. The resumed path is `lookup`, then `answer`. History count is 4. Another thread, `ticket-other`, has an empty next and empty values. The SQLite tables are `checkpoints` and `writes`.

### Postgres swap, line by line

{block('src/helpdesk_checkpoint/postgres.py', 'python')}

Lines 7 through 10 show the local lab: `SqliteSaver.from_conn_string` opens the SQLite file, and `build_graph` receives that saver. Lines 12 through 16 show production: `PostgresSaver.from_conn_string` opens the PostgreSQL URI, `saver.setup()` creates the checkpoint tables once, and `build_graph(saver)` stays the same. The graph, the thread id, and `invoke(None)` do not change. Only the saver changes.

```bash
uv run python -m helpdesk_checkpoint.demo --case postgres
uv run pytest -q
```

{out('uv run python -m helpdesk_checkpoint.demo --case postgres')}

{out('uv run pytest -q')}

The postgres case imports `PostgresSaver` and does not open a server. Five tests passed.

### Production mapping

SQLite is a local file, which is enough for one machine and for these offline tests. A production service can run more than one worker, so the checkpoint store should be shared. That is why `PostgresSaver` exists. Call `setup` once when the tables are first created. Keep the thread id stable for one ticket, and do not reuse it for a different ticket. Resume with `invoke(None)` only when the saved next node is the step you intend to continue. A checkpoint saves progress. It does not prove the saved article is still correct. Protect the database, because it holds the help-desk state.
"""

md = MD.read_text()
if "## Lesson 30:" in md:
    start = md.index("## Lesson 30:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28 and 29."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29 and 30."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 30: LangGraph SQLite/PostgreSQL Checkpointing & Crash Recovery](#lesson-30-langgraph-sqlitepostgresql-checkpointing--crash-recovery)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 29:")][0]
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
