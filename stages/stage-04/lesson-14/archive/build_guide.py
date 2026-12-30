#!/usr/bin/env python3
"""Append Lesson 14 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-04/lesson-14"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson14")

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
## Lesson 14: Hybrid Retrieval: Combining BM25 Lexical Search + Dense Vectors with Reciprocal Rank Fusion (RRF)

Folder: `stages/stage-04/lesson-14/`

Lesson 13 ranked chunks by cosine similarity. This lesson adds a real Okapi BM25 lexical ranker and real reciprocal rank fusion. BM25 scores shared terms, so the question `How can I work from home?` scores every chunk `0.0000`. The dense side is the Lesson 13 concept embedding. That dense side is a simplified stand-in for a learned embedding model: replace `embed()` with a sentence-transformers encoder, or another embedding model, and keep the same cosine ranking. BM25 and reciprocal rank fusion are the real formulas, not stand-ins.

The opposite failure is the exact hostname `examplecorp.com`. BM25 ranks `vpn-remote` first because that chunk contains `examplecorp` and `com`. The concept embedding has no dimension for those tokens, so every dense score is `0.0000`. Fusion keeps the list that has positive evidence.

### Setup

```bash
cd stages/stage-04/lesson-14
uv sync
```

### BM25, line by line

{block('src/hybrid/bm25.py', 'python')}

`K1 = 1.5` and `B = 0.75` are the Lucene and Elasticsearch defaults. `K1` controls how quickly repeated terms stop adding score. `B` controls the penalty for a long chunk.

`tokenize` lowercases the text, replaces `wi-fi` with `wifi`, and keeps runs of letters and digits. `examplecorp.com` becomes `examplecorp` and `com`.

`idf` uses the Lucene form, the log of 1 plus `(N - df + 0.5) / (df + 0.5)`. Adding 1 keeps the weight positive even when a term appears in every chunk.

`bm25_scores` computes the average chunk length, then for each query term that appears in a chunk adds `idf * (freq * (K1 + 1)) / (freq + K1 * (1 - B + B * length / avgdl))`. A missing term adds nothing. Results are sorted by score, highest first, and ties fall back to chunk id. When every score is zero, that tie break can put `printer-queue` first. That order is not a relevance judgment.

### Reciprocal rank fusion, line by line

{block('src/hybrid/rrf.py', 'python')}

The fusion score of a chunk is the sum, over lists, of `1 / (k + rank)`. Ranks start at 1. `RRF_K = 60` is the usual default from the reciprocal rank fusion paper and in Elasticsearch and OpenSearch hybrid search.

`positive_hits` drops any hit whose own score is 0. A zero score is not evidence, so a tie broken only by chunk id cannot add fusion credit. If every hit in a list scores 0, that list adds nothing.

`reciprocal_rank_fusion` walks each list, adds `1 / (k + rank)` for each kept hit, and records which list and rank contributed. The fused rows are sorted by fusion score, then by chunk id. Fusion uses rank, not the raw BM25 or cosine value, so the two score scales do not need to match.

### The dense side is a stand-in

{block('src/hybrid/dense.py', 'python', 1, 19)}

The docstring says this is the Lesson 13 concept embedding, reused as the dense side. It is a hand-written concept list, not a learned model. In production, replace `embed()` with a learned encoder and keep cosine ranking. Then pass that dense order into the same fusion function.

### Runs

```bash
uv run python -m hybrid.demo --view bm25 --query home
uv run python -m hybrid.demo --view dense --query home
uv run python -m hybrid.demo --view bm25 --query host
uv run python -m hybrid.demo --view dense --query host
uv run python -m hybrid.demo --view fuse --query home
uv run python -m hybrid.demo --view fuse --query host
uv run python -m hybrid.demo --view fuse --query both
uv run pytest -v
```

{out('uv run python -m hybrid.demo --view bm25 --query home')}

Every BM25 score is `0.0000` and `matched=none`. Lexical search cannot rank the paraphrase.

{out('uv run python -m hybrid.demo --view dense --query home')}

`vpn-remote` ranks first at cosine `1.0000`.

{out('uv run python -m hybrid.demo --view bm25 --query host')}

`vpn-remote` ranks first at BM25 `2.3159`, matching `examplecorp` and `com`. `wifi-staff` is second at `0.9278`.

{out('uv run python -m hybrid.demo --view dense --query host')}

Every cosine is `0.0000`. The concept vector cannot see this exact hostname.

{out('uv run python -m hybrid.demo --view fuse --query home')}

BM25 has 0 positive hits. Dense has 3. Rank 1 is `vpn-remote` at rrf `0.0164`, from cosine rank 1.

{out('uv run python -m hybrid.demo --view fuse --query host')}

BM25 has 2 positive hits. Dense has 0. Rank 1 is `vpn-remote` at rrf `0.0164`, from BM25 rank 1.

{out('uv run python -m hybrid.demo --view fuse --query both')}

The query is `printer queue home`. Both lists have evidence. `printer-queue` is first in both, so its fusion score is `0.0328`. `vpn-remote` stays in the fused list from cosine rank 2, even though BM25 did not match it.

{out('uv run pytest -v')}

Ten checks pass.

### BM25 vs dense vs fusion

| Query | BM25 | Dense concept vector | Fusion |
|---|---|---|---|
| How can I work from home? | Every score 0 | vpn-remote first, cosine 1.0000 | vpn-remote first, from cosine rank 1 |
| examplecorp.com | vpn-remote first, BM25 2.3159 | Every score 0 | vpn-remote first, from BM25 rank 1 |
| printer queue home | printer-queue first | printer-queue first, vpn-remote second | printer-queue first from both lists |
"""

md = MD.read_text()
marker = "\n## Lesson 14:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 and 13.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 and 14.",
)
link = "- [Lesson 14: Hybrid Retrieval: Combining BM25 Lexical Search + Dense Vectors with Reciprocal Rank Fusion (RRF)](#lesson-14-hybrid-retrieval-combining-bm25-lexical-search--dense-vectors-with-reciprocal-rank-fusion-rrf)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 13:")][0]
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
PY = None
