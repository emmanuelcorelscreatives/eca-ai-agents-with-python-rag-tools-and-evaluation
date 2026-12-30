#!/usr/bin/env python3
"""Append Lesson 17 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-04/lesson-17"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson17")

def block(rel, lang, start=None, end=None):
    lines = (LAB / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=LAB, text=True, capture_output=True, env={**__import__("os").environ, "UV_LINK_MODE": "copy", "UV_NO_PROGRESS": "1"})
    return "```text\n" + (res.stdout + res.stderr).rstrip() + "\n```"

section = f"""
## Lesson 17: Query Rewriting, Multi-Query Expansion & Diagnosing Why Retrieval Missed the Right Chunk

Folder: `stages/stage-04/lesson-17/`

This lesson closes Stage 4. It builds on Lesson 14 hybrid retrieval, Lesson 15 access control and freshness, and Lesson 16 reranking. A contractor asks `Can a contractor borrow a spare computer?`. The answering chunk, `laptop-loaner`, uses different words: temporary workers, loaner laptops, and equipment forms. The original result list does not contain it. The first result is `laptop-request-log`, which repeats contractor, spare, and computer, but only says the help desk logs the request.

Reranking cannot recover a chunk that never reached the shortlist. The rewrite maps the user's words onto the policy vocabulary. Multi-query expansion keeps the original query, adds the rewrite and a short policy phrase, and fuses the ranked lists with reciprocal rank fusion. The diagnosis checklist says why the right chunk was missed.

The rewrite is a deterministic replacement table, not a language model. A production system would replace `rewrite_query()` with a local model or an API call that proposes rewrites, and keep the role filter, retrieval, multi-query fusion, and the diagnosis checklist.

### Setup

```bash
cd stages/stage-04/lesson-17
uv sync
```

### The new chunks

{block('chunks/chunks.json', 'json', 108, 138)}

`laptop-loaner` is the equipment rule, and employee, contractor, and admin may read it. `laptop-request-log` is the help desk note that shares the user's words. `laptop-admin-stock` is an administrator stock list, and only admin may read it.

### The original query misses the loaner rule

```bash
uv run python -m rewrite.demo --view original --role contractor
```

{out('uv run python -m rewrite.demo --view original --role contractor')}

The corpus has 13 chunks. Eligible before ranking is 9. Removed before ranking is `vpn-breakglass`, `wifi-staff`, `wifi-staff-2025`, and `laptop-admin-stock`. Original 1 is `laptop-request-log`, boosted 0.0323. `laptop-loaner` is absent from the original result list.

### Reranking cannot recover the missing chunk

```bash
uv run python -m rewrite.demo --view rerank --role contractor
```

{out('uv run python -m rewrite.demo --view rerank --role contractor')}

After reranking, `laptop-request-log` is still first, pair score 3.0. The rerank result says `laptop-loaner` is still absent, because reranking only reorders the shortlist.

### The rewrite table, line by line

{block('src/rewrite/rewrite.py', 'python', 1, 21)}

The docstring says the user asks in everyday words and the policy uses different words. The rewrite maps the user's wording onto the vocabulary of the documents, then the same Lesson 16 pipeline retrieves again.

{block('src/rewrite/rewrite.py', 'python', 29, 57)}

`ORIGINAL` is the spare computer question. `EXPECTED` is `laptop-loaner`. `REPLACEMENTS` changes `spare computer` to `loaner laptop`, `contractor` to `temporary worker`, and `borrow` to `receive`. The longer phrase is replaced first. `EXPANSIONS` keeps the original query, the rewritten question, and `loaner laptop equipment form`.

`rewrite_query()` copies the query, lowercases a working copy, and walks the replacement table. When a source phrase is present, it replaces that span and records the replacement. It returns the rewritten query and the replacements that applied. `retrieve()` then runs the role filter, BM25, the dense ranking, reciprocal rank fusion, and the freshness boost.

### The rewritten query finds the loaner rule

```bash
uv run python -m rewrite.demo --view rewrite --role contractor
```

{out('uv run python -m rewrite.demo --view rewrite --role contractor')}

The rewritten query is `Can a temporary worker receive a loaner laptop?`. Rewrite 1 is `laptop-loaner`, boosted 0.0322.

### Multi-query expansion

```bash
uv run python -m rewrite.demo --view multi --role contractor
```

{out('uv run python -m rewrite.demo --view multi --role contractor')}

q1 is the original question, and `laptop-loaner` is absent. q2 and q3 each put `laptop-loaner` at rank 1. After fusion, MULTI 1 is `laptop-loaner`, rrf 0.0328, from q2 rank 1 and q3 rank 1. MULTI 2 is `laptop-request-log`, rrf 0.0325.

### The diagnosis checklist

{block('src/rewrite/diagnose.py', 'python', 1, 16)}

The checklist checks, in order: corpus, access, vocabulary, retrieved, cutoff, lookalike, and rewrite. The first failing cause that explains the miss is the diagnosis.

```bash
uv run python -m rewrite.demo --view diagnose --role contractor
```

{out('uv run python -m rewrite.demo --view diagnose --role contractor')}

`laptop-loaner` is in the corpus and eligible for the contractor. The original query shares no content terms with it, and it is absent from the original result list. The cutoff is not the cause, because the chunk was not retrieved. `laptop-request-log` is first and shares computer, contractor, and spare. The rewritten query retrieves `laptop-loaner` at rank 1. The diagnosis result is vocabulary mismatch.

### An admin stock list can tie the answer

```bash
uv run python -m rewrite.demo --view multi --role admin
uv run python -m rewrite.demo --view diagnose --role admin
uv run pytest -v
```

{out('uv run python -m rewrite.demo --view multi --role admin')}

For admin, MULTI 1 is `laptop-admin-stock` and MULTI 2 is `laptop-loaner`. Both have rrf 0.0325. The tie breaks by chunk id, so the stock list comes first. The multi result says `laptop-loaner` is rank 2 after multi-query fusion.

{out('uv run pytest -v')}

### Stage 4 mini-challenge

The challenge is in `stages/stage-04/lesson-17/challenge/`. A contractor asks `Why is my printout stuck?`. `printer-queue` is absent from that original result list. Rewrite the question toward `print job stays in the queue`. The worked answer is in `stages/stage-04/lesson-17/solution/`.

### Production mapping

A production rewriter is often a small language model prompt that proposes one rewrite or several paraphrases. Keep the original query in the expansion, because a rewrite can drift and drop a constraint, a product name, or a negation. Fuse the lists, then rerank the fused shortlist. Do not rewrite a query in a way that asks for a chunk the role cannot read. Log the original query, the rewrites, and the diagnosis. Each extra query is another retrieval. When two chunks share the same fusion score, a stable tie break can put a related admin note ahead of the rule the user needed.
"""

md = MD.read_text()
marker = "\n## Lesson 17:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 and 16.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 and 17.",
)
link = "- [Lesson 17: Query Rewriting, Multi-Query Expansion & Diagnosing Why Retrieval Missed the Right Chunk](#lesson-17-query-rewriting-multi-query-expansion--diagnosing-why-retrieval-missed-the-right-chunk)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 16:")][0]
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
