#!/usr/bin/env python3
"""Append Lesson 38 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-09/lesson-38"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson38")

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
## Lesson 38: Answer Evaluation in pytest with DeepEval (Faithfulness & Answer Relevancy)

Folder: `stages/stage-09/lesson-38/`

This lesson continues Stage 9. Lesson 37 scored retrieval with a golden dataset. Lesson 38 scores the answer with DeepEval faithfulness and answer relevancy, locked in pytest.

The lab is local, deterministic, and offline. The local judge implements the DeepEval base model interface, so no hosted model API is called.

### Answer cases and failure first

```bash
cd stages/stage-09/lesson-38
uv sync
uv run python -m answer_eval.demo --case answers
uv run python -m answer_eval.demo --case invented-window
```

{out('uv run python -m answer_eval.demo --case answers')}

The answer set has four cases. Every case asks what the refund window is, and the retrieval context says refunds are available within 30 days of purchase.

{out('uv run python -m answer_eval.demo --case invented-window')}

The invented answer says 90 days. The faithfulness verdict is no, because the claim says 90 and the retrieval context says 30. Faithfulness is 0.0000. Answer relevancy is 1.0000, because the answer still talks about refunds.

### Judge verdicts, line by line

{block('src/answer_eval/judge.py', 'python', 63, 92)}

Line 64 defines the faithfulness verdict. Lines 65 and 66 collect numbers from the claim and the context. Line 67 finds shared content words. Line 68 rejects a claim when both sides have numbers, those numbers do not overlap, and the claim still shares words with the context. That is the 90 versus 30 contradiction. Lines 73 through 75 accept a claim whose content words are already in the context. Lines 76 through 79 mark a partial overlap as borderline. Lines 81 through 83 reject a claim that shares no content words with the context. Line 87 defines the relevancy verdict. Line 88 accepts a statement that shares a content word with the question. Lines 89 through 92 reject a statement that does not address the question.

### DeepEval metrics, line by line

{block('src/answer_eval/evaluate.py', 'python', 10, 32)}

Line 10 sets the threshold to 0.75. Line 16 creates the local judge. Lines 18 through 24 build FaithfulnessMetric with that judge, synchronous mode, reasons enabled, and ambiguous claims penalized. Lines 25 through 30 build AnswerRelevancyMetric with the same threshold and judge. Line 31 measures faithfulness. DeepEval extracts truths from the retrieval context, extracts claims from the answer, asks the judge for one verdict per claim, and calculates the score. Line 32 measures answer relevancy. DeepEval splits the answer into statements, asks whether each statement addresses the question, and calculates the score.

{block('src/answer_eval/cases.py', 'python', 25, 30)}

Lines 25 through 30 build the DeepEval test case from the question, the answer, and the retrieval context.

### Grounded, off-topic, and mixed answers

```bash
uv run python -m answer_eval.demo --case grounded
uv run python -m answer_eval.demo --case off-topic
uv run python -m answer_eval.demo --case mixed
```

{out('uv run python -m answer_eval.demo --case grounded')}

The grounded answer scores 1.0000 on both metrics and passes both checks.

{out('uv run python -m answer_eval.demo --case off-topic')}

The cafeteria answer scores 0.0000 on both metrics and fails both checks.

{out('uv run python -m answer_eval.demo --case mixed')}

The mixed answer scores 0.5000 on both metrics. Both checks fail because 0.5000 is below 0.75.

### Pytest locks

```bash
uv run pytest -q
```

{out('uv run pytest -q')}

Six tests passed.

{block('tests/test_answer_eval.py', 'python', 1, 60)}

The tests lock the four case ids, the grounded pass, the invented-window faithfulness failure, the off-topic relevancy failure, the mixed 0.5000 scores, and a direct DeepEval metric call inside pytest.

### Production mapping

A hosted judge can vary across runs and costs time on every pull request. Keep deterministic checks for cases you can lock. Read the threshold: 0.5 would have passed the mixed answer. Keep faithfulness and answer relevancy together, because a relevant answer can still contradict the retrieved context.
"""

md = MD.read_text()
if "## Lesson 38:" in md:
    start = md.index("## Lesson 38:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36 and 37."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37 and 38."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 38: Answer Evaluation in pytest with DeepEval (Faithfulness & Answer Relevancy)](#lesson-38-answer-evaluation-in-pytest-with-deepeval-faithfulness--answer-relevancy)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 37:")][0]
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
