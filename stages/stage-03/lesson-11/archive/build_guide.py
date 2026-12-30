#!/usr/bin/env python3
"""Append Lesson 11 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-03/lesson-11"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson11")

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
## Lesson 11: Structure-Aware & Contextual Chunking: Preventing Split-Policy & Lost-Header Failures

Folder: `stages/stage-03/lesson-11/`

Lesson 10 extracted text and kept the heading path and the source location. This lesson turns those blocks into chunks. The naive chunker joins every extracted line and cuts fixed windows of 90 characters, which can split a policy and drop the heading. The structure-aware chunker keeps each paragraph and table row whole. The contextual chunker prepends the source file, the heading path, and the line or page.

### Setup

```bash
cd stages/stage-03/lesson-11
uv sync
```

### Failure first: the naive chunker

{block('naive/naive_chunk.py', 'python')}

The naive script imports `extract_all`, the Lesson 10 extractor, so the input is the extracted blocks. `WINDOW` is 90. `naive_chunks` joins every block text with a space, then slices that string every 90 characters. It does not look at headings, sentences, or source files.

```bash
uv run python naive/naive_chunk.py
```

{out('uv run python naive/naive_chunk.py')}

It prints `chunks: 11`. Chunk 6 ends with `split tunneling is disabled for`, and chunk 7 begins with `every VPN connection`. The last line says fixed windows can split a policy and drop the heading.

### The chunker, line by line

{block('src/doc_chunk/chunk.py', 'python')}

`_chunk` builds one chunk from one block. If the heading path is empty, `heading` becomes `(none)`, so the context line still has a place for the heading. The context joins the source, the heading, and the location with a vertical bar. The returned dictionary keeps an id, the source, the heading path, the location, the kind, the text, the context, and the contextual text. The contextual text is the context, then a newline, then the rule.

`chunk_blocks` starts with an empty list and walks the extracted blocks. If a block is a heading, it continues, and that heading is not stored as its own chunk. Otherwise it appends one chunk. A rule is not cut in the middle because the unit is the extracted block, and Lesson 10 already kept each paragraph and each table row whole. `chunk_all` extracts the sources folder and passes those blocks to `chunk_blocks`. `rule_is_whole` checks whether a sentence appears inside one chunk text.

### Governed chunk views

```bash
uv run python -m doc_chunk.demo --view all
uv run python -m doc_chunk.demo --view policy
uv run python -m doc_chunk.demo --view context
uv run python -m doc_chunk.demo --view tables
uv run pytest -v
```

{out('uv run python -m doc_chunk.demo --view all')}

The full view prints `chunks: 12`. Heading blocks are skipped. `chunk-08` keeps the whole split tunneling sentence under `VPN Policy 2027 > Split Tunneling` at line 7.

{out('uv run python -m doc_chunk.demo --view policy')}

The policy view prints three chunks from `vpn-policy.md`. The split tunneling sentence stays in one chunk.

{out('uv run python -m doc_chunk.demo --view context')}

The context view prints the context line, then the text. The split tunneling chunk starts with `vpn-policy.md | VPN Policy 2027 > Split Tunneling | line 7`.

{out('uv run python -m doc_chunk.demo --view tables')}

Both table rows stay whole, with column names attached to the values, under `Printer Queue Guide > Queue Actions` at lines 7-10.

{out('uv run pytest -v')}

Ten checks pass. They lock the whole rule and the prepended context.

### Naive windows vs. structure-aware chunks

| Case | Naive chunker | Governed chunker |
|---|---|---|
| Split tunneling rule | Split across chunk 6 and chunk 7 | One chunk, whole sentence, line 7 |
| Heading path | Not attached | Prepended with the source and location |
| Table row | Can be cut by the 90-character window | One row, with symptom and action together |
| Heading block | Joined into the character stream | Skipped as its own chunk, kept as context |
"""

md = MD.read_text()
marker = "\n## Lesson 11:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9 and 10.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 and 11.",
)
link = "- [Lesson 11: Structure-Aware & Contextual Chunking: Preventing Split-Policy & Lost-Header Failures](#lesson-11-structure-aware--contextual-chunking-preventing-split-policy--lost-header-failures)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 10:")][0]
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
