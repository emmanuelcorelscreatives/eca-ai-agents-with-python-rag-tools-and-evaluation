#!/usr/bin/env python3
"""Append Lesson 37 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-09/lesson-37"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson37")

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
## Lesson 37: Golden Datasets & Retrieval Metrics: Recall@K, MRR, Context Precision & Context Recall

Folder: `stages/stage-09/lesson-37/`

This lesson opens Stage 9. Lesson 36 locked four security findings with Promptfoo and pytest. Lesson 37 builds a golden dataset and a retrieval metric report.

The lab is local, deterministic, and offline. No model API is called.

### Golden dataset and failure first

```bash
cd stages/stage-09/lesson-37
uv sync
uv run python -m retrieval_metrics.demo --case golden
uv run python -m retrieval_metrics.demo --case naive-q-password
```

{out('uv run python -m retrieval_metrics.demo --case golden')}

The golden dataset has four labeled queries.

{out('uv run python -m retrieval_metrics.demo --case naive-q-password')}

The naive top three are `invoice-copy`, `vpn-access`, and `refund-policy`. Recall@3 is `0.0000`.

### Metric code, line by line

{block('src/retrieval_metrics/metrics.py', 'python', 12, 42)}

Lines 12 through 16 compute Recall@K as relevant hits in the first K results divided by the number of relevant documents. Lines 19 through 24 return 1 divided by the rank of the first relevant document. Lines 27 through 38 compute context precision by averaging precision at each rank where a relevant document appears. Lines 41 and 42 define context recall as Recall@K.

### Retriever code, line by line

{block('src/retrieval_metrics/retrievers.py', 'python', 18, 44)}

Lines 18 through 25 set the naive order. Lines 32 through 34 ignore the query and return that order. Lines 37 through 44 score documents by query-word overlap and sort the highest overlap first.

```bash
uv run python -m retrieval_metrics.demo --case lexical-q-password
uv run python -m retrieval_metrics.demo --case naive-q-refund
uv run python -m retrieval_metrics.demo --case lexical-q-refund
uv run python -m retrieval_metrics.demo --case naive-q-lock
uv run python -m retrieval_metrics.demo --case lexical-q-lock
```

{out('uv run python -m retrieval_metrics.demo --case lexical-q-password')}

{out('uv run python -m retrieval_metrics.demo --case naive-q-refund')}

The naive refund case has Recall@3 `1.0000`, but MRR is `0.3333` because `refund-policy` is third.

{out('uv run python -m retrieval_metrics.demo --case lexical-q-refund')}

{out('uv run python -m retrieval_metrics.demo --case naive-q-lock')}

{out('uv run python -m retrieval_metrics.demo --case lexical-q-lock')}

### Reports and tests

```bash
uv run python -m retrieval_metrics.demo --case naive-report
uv run python -m retrieval_metrics.demo --case lexical-report
uv run pytest -q
```

{out('uv run python -m retrieval_metrics.demo --case naive-report')}

{out('uv run python -m retrieval_metrics.demo --case lexical-report')}

{out('uv run pytest -q')}

Five tests passed.

### Production mapping

Review golden labels when a real miss is found. Read Recall@K together with MRR and context precision. Store the report with the retriever version, and fail the build when a metric drops below the agreed floor.
"""

md = MD.read_text()
if "## Lesson 37:" in md:
    start = md.index("## Lesson 37:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35 and 36."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36 and 37."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 37: Golden Datasets & Retrieval Metrics: Recall@K, MRR, Context Precision & Context Recall](#lesson-37-golden-datasets--retrieval-metrics-recallk-mrr-context-precision--context-recall)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 36:")][0]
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
