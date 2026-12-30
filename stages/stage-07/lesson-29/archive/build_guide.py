#!/usr/bin/env python3
"""Append Lesson 29 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-07/lesson-29"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson29")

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
## Lesson 29: Stateful Workflows with LangGraph 1.3.x: Directed State Graphs, Nodes & Conditional Edges

Folder: `stages/stage-07/lesson-29/`

This is the third lesson of Stage 7. Lesson 28 held a PydanticAI write until a reviewer approved or denied it. That decision happened outside the agent run. Lesson 29 keeps the help-desk state inside a LangGraph state graph and lets a conditional edge choose the next node.

A straight-line flow always takes the answer step. For the unknown topic `vpn`, the naive article is `not found`, the naive route is still `answer`, the naive answer is `answered: not found`, and the naive path is `lookup`, then `answer`.

The state graph looks up the topic first. `route_after_lookup` returns `missing` when the article is `not found`, and `answer` otherwise. The printer case ends with route `answer` and path `lookup`, then `answer`. The unknown case ends with route `missing` and path `lookup`, then `missing`.

The lab installs `langgraph==1.3.6` and stays offline. No model provider is called.

### Setup

```bash
cd stages/stage-07/lesson-29
uv sync
uv run python -m helpdesk_graph.demo --case version
```

{out('uv run python -m helpdesk_graph.demo --case version')}

### Failure first: the straight-line flow

```bash
uv run python -m helpdesk_graph.demo --case naive
```

{out('uv run python -m helpdesk_graph.demo --case naive')}

The naive flow looks up `vpn`. The lookup returns `not found`. The function still sets route to `answer` and still records the path `lookup`, then `answer`.

### Naive flow

{block('src/helpdesk_graph/naive.py', 'python')}

Line 6 defines `naive_flow`. Line 7 calls `lookup_article` with the topic. Lines 8 through 14 return the state. Line 11 sets route to `answer` with no check. Line 12 builds `answered:` followed by the article, even when the article is `not found`. Line 13 records the path `lookup`, then `answer`.

### Article lookup

{block('src/helpdesk_graph/knowledge.py', 'python')}

Lines 3 through 6 store the printer article and the guest article. Lines 9 and 10 define `lookup_article`. Line 10 returns the article, or `not found` when the topic is absent. The naive flow uses that result and then ignores it when it chooses the next step.

### State, lookup, and the router

{block('src/helpdesk_graph/graph.py', 'python', 1, 32)}

Line 5 imports `END`, `START`, and `StateGraph` from `langgraph.graph`. Lines 10 through 15 define `HelpDeskState`, a `TypedDict` with topic, article, route, answer, and path. Lines 18 through 20 define `lookup`. Line 19 looks up the topic from the state. Line 20 returns the article and appends `lookup` to the path. Lines 23 through 26 define `route_after_lookup`. Line 24 checks whether the article is `not found`. Line 25 returns `missing`. Line 26 returns `answer`. The router returns a name. It does not run the next node itself. Lines 29 through 32 begin the answer node, which records route `answer`.

### Nodes, conditional edges, and compile

{block('src/helpdesk_graph/graph.py', 'python', 33, 65)}

Line 33 appends `answer` to the path. Lines 37 through 42 define `missing`. Line 39 sets route to `missing`. Line 40 returns `no article for` the topic. Line 41 appends `missing` to the path. Lines 45 through 58 build the graph. Line 46 creates `StateGraph` with `HelpDeskState`. Lines 47 through 49 add the lookup, answer, and missing nodes. Line 50 adds an edge from `START` to `lookup`. Lines 51 through 55 call `add_conditional_edges` from `lookup`, with `route_after_lookup` and a path map from `answer` to `answer` and from `missing` to `missing`. Lines 56 and 57 add edges from answer and missing to `END`. Line 58 returns `builder.compile()`. Compile checks the graph and prepares `invoke`. Line 61 stores the compiled graph. Lines 64 and 65 define `run_topic`, which calls `graph.invoke` with an empty article, route, answer, and path.

### A known topic takes the answer node

```bash
uv run python -m helpdesk_graph.demo --case printer
```

{out('uv run python -m helpdesk_graph.demo --case printer')}

The graph starts at `START` and enters lookup. Lookup finds the printer article. The router returns `answer`, so the conditional edge enters the answer node. The path is `lookup`, then `answer`.

### Unknown topic, graph edges, and tests

```bash
uv run python -m helpdesk_graph.demo --case unknown
uv run python -m helpdesk_graph.demo --case graph
uv run pytest -q
```

{out('uv run python -m helpdesk_graph.demo --case unknown')}

{out('uv run python -m helpdesk_graph.demo --case graph')}

{out('uv run pytest -q')}

The unknown case looks up `vpn`, finds no article, and takes the missing node. The path is `lookup`, then `missing`. The compiled graph has nodes `__end__`, `__start__`, `answer`, `lookup`, and `missing`. `START` goes to lookup on a direct edge. Lookup goes to answer and to missing on conditional edges. Answer and missing go to `END` on direct edges. Five tests passed.

### Production mapping

This lab keeps state in memory for one invoke. A production workflow can pause, crash, or wait for a person, so the state must be saved by a checkpointer. That is the next lesson. Keep the router small and deterministic. If the router reads a field that a node did not write, the edge can choose the wrong track. Record the path, because the path shows which nodes actually ran. Do not treat a missing article as an answered ticket. A graph makes the branch visible. It does not make the article true.
"""

md = MD.read_text()
if "## Lesson 29:" in md:
    start = md.index("## Lesson 29:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27 and 28."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28 and 29."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 29: Stateful Workflows with LangGraph 1.3.x: Directed State Graphs, Nodes & Conditional Edges](#lesson-29-stateful-workflows-with-langgraph-13x-directed-state-graphs-nodes--conditional-edges)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 28:")][0]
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
