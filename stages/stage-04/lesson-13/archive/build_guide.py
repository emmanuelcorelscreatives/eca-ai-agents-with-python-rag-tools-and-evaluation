#!/usr/bin/env python3
"""Append Lesson 13 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-04/lesson-13"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson13")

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
## Lesson 13: Embeddings, Similarity Metrics & Local Vector Indexing (SQLite/DuckDB + Qdrant/pgvector)

Folder: `stages/stage-04/lesson-13/`

Lesson 12 recorded what was ingested. This lesson starts Stage 4. A keyword search counts shared words, so the question `How can I work from home?` misses the VPN remote-access chunk, which says VPN and not home. The local embedding puts synonyms on the same concept dimension, scales the vector to length 1, and compares directions with cosine similarity. The vectors are stored in SQLite and searched by cosine.

### Setup

```bash
cd stages/stage-04/lesson-13
uv sync
```

### Failure first: the naive keyword search

{block('naive/naive_search.py', 'python')}

The query is fixed as `How can I work from home?`, so every run asks the same question. `tokens` lowercases the text and keeps letters and digits. It returns a set, so a repeated word counts once. That is fine for exact overlap, and it is also why a synonym cannot help: `home` and `VPN` are different strings. `main` loads the six chunks and takes the intersection of the query words and the chunk words. The rows are sorted by shared-word count, then by chunk id. A stable order is not a match.

```bash
uv run python naive/naive_search.py
```

{out('uv run python naive/naive_search.py')}

Every chunk has `shared words=0`. The last line says keyword search misses the VPN remote-access rule.

### Embeddings and cosine, line by line

{block('src/vector_index/embed.py', 'python', 8, 44)}

`CONCEPTS` is a tuple, not a list, so the dimension order cannot be changed by accident while the program runs. If the order changed between indexing and search, the same position would mean a different concept, and cosine would compare the wrong dimensions. `home` is listed under `vpn`, which is why the work-from-home question lands on the vpn dimension.

`tokens` lowercases the text and replaces `wi-fi` with `wifi` before splitting. Without that replacement, the hyphen would split `wi-fi` into `wi` and `fi`, and the wifi dimension would miss the office network chunk.

`embed` walks `CONCEPTS` in order and counts every synonym, including repeats. It then normalizes the vector. `l2_normalize` returns the zero vector unchanged when the length is zero. Without that check, dividing by zero would crash on a text that matches no concept. Otherwise each value is divided by the length, so the vector has length 1.

`cosine` checks that both vectors have the same number of dimensions. Without that check, `zip` would silently drop the extra dimensions and return a score for vectors that are not comparable. Because both vectors are already length 1, the dot product is the cosine. If they were not normalized, a long chunk could score higher only because its counts were larger.

### The SQLite index and search, line by line

{block('src/vector_index/index.py', 'python', 17, 56)}

`build_index` creates the output folder if it is missing. If the database file already exists, it deletes it before creating the table. Without that delete, a second run could fail because the table already exists, or it could keep old rows beside new ones. `chunk_id` is the primary key, so the same chunk cannot be inserted twice. The chunks are sorted by chunk id before insert. Each embedding is saved as JSON text, because SQLite has no vector type in this lab.

`search` embeds the query with the same `embed` function used for the chunks. If the query used a different concept list, the dimensions would not line up. It reads every stored row, ordered by chunk id, scores it with cosine, and sorts by cosine from high to low. Ties are broken by chunk id, so two runs return the same order. The limit keeps the top three.

### Embedding, index, and search views

```bash
uv run python -m vector_index.demo --view embed
uv run python -m vector_index.demo --view index
uv run python -m vector_index.demo --view search
uv run pytest -v
```

{out('uv run python -m vector_index.demo --view embed')}

The query vector is `[1.000, 0.000, 0.000, 0.000, 0.000, 0.000]`. `vpn-remote` has the same vector, and its cosine is `1.000`. `vpn-split` has cosine `0.447`. `vpn-mfa` has cosine `0.316`. The Wi-Fi and printer chunks have cosine `0.000`.

{out('uv run python -m vector_index.demo --view index')}

Six vectors are stored, with six dimensions.

{out('uv run python -m vector_index.demo --view search')}

Rank 1 is `vpn-remote` at cosine `1.000`. Rank 2 is `vpn-split` at `0.447`. Rank 3 is `vpn-mfa` at `0.316`.

{out('uv run pytest -v')}

Ten checks pass.

### Keyword search vs. vector search

| Case | Keyword search | Vector search |
|---|---|---|
| Query says home, chunk says VPN | Shared words 0 | Cosine 1.000 for vpn-remote |
| Split tunneling chunk also says VPN | Not matched by home | Cosine 0.447, ranked second |
| Printer chunk | Shared words 0 | Cosine 0.000 |
| Second run | Stable order, no meaning match | Same ranking |

This lab embedding is a small concept list written by hand. It can match home to VPN only because home was listed as a vpn synonym. Keep the same embedding model for the chunks and for the query. SQLite is enough for a small local index. A larger corpus usually stores vectors in Qdrant, pgvector, or DuckDB.
"""

md = MD.read_text()
marker = "\n## Lesson 13:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 and 13.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 and 13.",
)
link = "- [Lesson 13: Embeddings, Similarity Metrics & Local Vector Indexing (SQLite/DuckDB + Qdrant/pgvector)](#lesson-13-embeddings-similarity-metrics--local-vector-indexing-sqliteduckdb--qdrantpgvector)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 12:")][0]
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
