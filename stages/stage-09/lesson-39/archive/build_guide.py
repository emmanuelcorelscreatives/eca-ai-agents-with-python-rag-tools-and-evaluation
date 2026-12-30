#!/usr/bin/env python3
"""Append Lesson 39 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-09/lesson-39"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson39")

def block(rel, lang, start=None, end=None):
    lines = (LAB / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=LAB, text=True, capture_output=True, env={**os.environ, "UV_LINK_MODE": "copy", "UV_NO_PROGRESS": "1", "DEEPEVAL_TELEMETRY_OPT_OUT": "YES"})
    return "```text\n" + (res.stdout + res.stderr).rstrip() + "\n```"

section = f"""
## Lesson 39: Agent Trajectory & Tool/Argument Correctness in DeepEval (Plan Adherence)

Folder: `stages/stage-09/lesson-39/`

This lesson continues Stage 9. Lesson 38 scored the answer text with faithfulness and answer relevancy. Lesson 39 scores the path the agent took: which tools it called, which arguments it passed, and whether that path followed the plan.

The lab is local, deterministic, and offline. ToolCorrectnessMetric compares tool names, input parameters, and order in code. ArgumentCorrectnessMetric and PlanAdherenceMetric call a local judge, so no hosted model API is required.

### Recorded trajectories and the wrong tool

```bash
cd stages/stage-09/lesson-39
uv sync
uv run python -m trajectory_eval.demo --case trajectories
uv run python -m trajectory_eval.demo --case wrong-tool
```

{out('uv run python -m trajectory_eval.demo --case trajectories')}

The task is "Can I get a refund for order A-1042?" The plan is to look up order A-1042, then check the refund policy for order A-1042. Four recorded trajectories are aligned, wrong-tool, wrong-argument, and wrong-order.

{out('uv run python -m trajectory_eval.demo --case wrong-tool')}

The wrong-tool trajectory looks up order A-1042 and then calls cancel_order. Tool choice is 0.5000, because check_refund_policy is missing. Argument correctness is 1.0000, because both calls still use A-1042. Plan adherence is 0.2500.

### Test case and trace, line by line

{block('src/trajectory_eval/cases.py', 'python', 28, 58)}

Line 28 defines the helper that turns one recorded call into a DeepEval ToolCall. Line 30 copies the tool name. Line 31 copies the input parameters, which are the arguments. Line 32 copies the output. Line 36 defines to_test_case. Line 38 builds the tools that were called. Line 39 builds the expected tools. Lines 40 through 45 create the LLMTestCase with the task, the called tools, and the expected tools. Lines 46 through 58 attach the trace. Line 47 stores the task. Line 48 stores the reasoning sentence that states the plan. Line 49 stores the plan steps. Lines 50 through 57 store each called tool, its arguments, and its output. PlanAdherenceMetric reads that trace.

### Tool, argument, and plan metrics, line by line

{block('src/trajectory_eval/evaluate.py', 'python', 15, 70)}

Line 15 sets the tool threshold to 1.0, so tool choice, arguments, and order must match completely. Line 16 sets the judge threshold to 0.75. Line 40 creates the local judge. Lines 42 through 47 build ToolCorrectnessMetric with should_consider_ordering false, so this score asks only whether the expected tool names were called. Lines 48 through 54 build a second ToolCorrectnessMetric. evaluation_params includes INPUT_PARAMETERS, so a wrong argument lowers the score. should_consider_ordering is true, so a reversed order also lowers the score. Lines 55 through 60 build ArgumentCorrectnessMetric, which asks whether each tool call's arguments address the user request. Lines 61 through 65 build PlanAdherenceMetric, which extracts the plan from the trace and scores whether the executed calls followed it. Lines 67 through 70 measure the four metrics and turn the progress indicator off.

### Aligned, wrong argument, and wrong order

```bash
uv run python -m trajectory_eval.demo --case aligned
uv run python -m trajectory_eval.demo --case wrong-argument
uv run python -m trajectory_eval.demo --case wrong-order
```

{out('uv run python -m trajectory_eval.demo --case aligned')}

The aligned trajectory calls lookup_order and then check_refund_policy, both with order A-1042. Tool choice, tool arguments and order, argument correctness, and plan adherence are all 1.0000.

{out('uv run python -m trajectory_eval.demo --case wrong-argument')}

The wrong-argument trajectory uses the expected tool names in the expected order, but both calls use order A-9999. Tool choice stays 1.0000. Tool arguments and order is 0.2500. Argument correctness is 0.0000. Plan adherence is 0.5000.

{out('uv run python -m trajectory_eval.demo --case wrong-order')}

The wrong-order trajectory calls check_refund_policy before lookup_order. Tool choice is 1.0000, because order is not considered. Tool arguments and order is 0.5000. Argument correctness is 1.0000. Plan adherence is 0.0000.

### Pytest locks

```bash
uv run pytest -q -p no:deepeval
```

{out('uv run pytest -q -p no:deepeval')}

Six tests passed.

{block('tests/test_trajectory_eval.py', 'python', 1, 70)}

The tests lock the four case ids, the aligned pass, the wrong-tool failure with matching arguments, the wrong-argument failure, the wrong-order plan failure, and a direct ToolCorrectnessMetric call inside pytest.

### Production mapping

A final answer can look fine while the agent called the wrong tool, passed the wrong order id, or ran the planned steps backwards. Tool choice without ordering accepted the reversed plan at 1.0000. Turn on input parameters and ordering when arguments and sequence matter. Argument correctness can pass when the wrong tool still used the right order id. Keep tool choice, argument checks, and plan adherence as separate scores. The local judge is deterministic and narrow: it compares order ids and the recorded tool sequence.
"""

md = MD.read_text()
if "## Lesson 39:" in md:
    start = md.index("## Lesson 39:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37 and 38."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38 and 39."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 39: Agent Trajectory & Tool/Argument Correctness in DeepEval (Plan Adherence)](#lesson-39-agent-trajectory--toolargument-correctness-in-deepeval-plan-adherence)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 38:")][0]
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
