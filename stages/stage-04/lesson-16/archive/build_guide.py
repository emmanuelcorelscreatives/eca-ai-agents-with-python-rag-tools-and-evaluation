#!/usr/bin/env python3
"""Append Lesson 16 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-04/lesson-16"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson16")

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
## Lesson 16: Cross-Encoder Reranking: Reordering Candidates for Precision

Folder: `stages/stage-04/lesson-16/`

Lesson 15 leaves a short candidate list after the role filter, fusion, and the freshness boost. This lesson reranks that list. A cross-encoder reads the query and one candidate together. The lab pair score is a deterministic stand-in for a learned cross-encoder: replace `pair_score()` with a sentence-transformers `CrossEncoder`, and keep the role filter, the candidate cutoff, and the sort.

### Setup

```bash
cd stages/stage-04/lesson-16
uv sync
```

### The new chunks

{block('chunks/chunks.json', 'json', 58, 71)}

`wifi-visitor` says a visitor is placed on the guest network and is not admitted to the employee wireless network. `wifi-visitor-log` says staff Wi-Fi join requests from visitors are logged by the help desk. Both allow employee, contractor, and admin.

### Failure first: the log is first

```bash
uv run python -m rerank.demo --view candidates --role contractor --query visitor
```

{out('uv run python -m rerank.demo --view candidates --role contractor --query visitor')}

For the contractor, removed before ranking is `vpn-breakglass`, `wifi-staff`, and `wifi-staff-2025`. Candidate 1 is `wifi-visitor-log`, boosted `0.0642`. Candidate 3 is `wifi-visitor`, boosted `0.0596`. The log shares the question words and does not answer whether a visitor may join.

### The pair score, line by line

{block('src/rerank/cross_encoder.py', 'python')}

`tokens` treats `visitors` as `visitor`. `asks_permission` is true for `allowed`, or for `can` together with `join` or `visitor`. `states_decision` looks for `not admitted`, `cannot`, `must use`, `use the guest`, or `instead`. `pair_score` starts from the shared content terms, adds 4 when a permission question meets a decision, and subtracts 3 when a permission question meets a chunk that only says a request was logged. `rerank` scores only the shortlist and sorts by pair score, then by the earlier candidate rank.

### Pair scores

```bash
uv run python -m rerank.demo --view pair --role contractor --query visitor
```

{out('uv run python -m rerank.demo --view pair --role contractor --query visitor')}

`wifi-visitor-log` shares join, staff, visitor, and wifi, and scores `1.0` because it is logged only. `wifi-visitor` shares visitor, states a decision, and scores `5.0`.

### Rerank the contractor shortlist

```bash
uv run python -m rerank.demo --view rerank --role contractor --query visitor
```

{out('uv run python -m rerank.demo --view rerank --role contractor --query visitor')}

`wifi-visitor` moves from candidate 3 to rank 1. The reranker only saw chunks this role may read, and it only reordered the shortlist.

### The employee can read the staff guide

```bash
uv run python -m rerank.demo --view rerank --role employee --query visitor
```

{out('uv run python -m rerank.demo --view rerank --role employee --query visitor')}

An employee may read `wifi-staff`. After reranking, `wifi-staff` is first with pair score `6.0`, because it says visitors use the guest network instead.

### A cutoff of 2 cannot recover the answer

```bash
uv run python -m rerank.demo --view candidates --role contractor --query visitor --top 2
uv run python -m rerank.demo --view rerank --role contractor --query visitor --top 2
uv run pytest -v
```

{out('uv run python -m rerank.demo --view rerank --role contractor --query visitor --top 2')}

With top 2, `wifi-visitor` is not in the shortlist, so `wifi-visitor-log` stays first after reranking.

{out('uv run pytest -v')}

### Production mapping

A learned cross-encoder scores the concatenated query and passage, once per candidate. Retrieve a shortlist first, often 20 to 100 candidates, then rerank only that shortlist. Do not send chunks the role filter removed. Do not cut the shortlist so small that the answering chunk never arrives. Reranking improves precision. It does not repair a recall miss.
"""

md = MD.read_text()
marker = "\n## Lesson 16:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14 and 15.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 and 16.",
)
link = "- [Lesson 16: Cross-Encoder Reranking: Reordering Candidates for Precision](#lesson-16-cross-encoder-reranking-reordering-candidates-for-precision)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 15:")][0]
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
