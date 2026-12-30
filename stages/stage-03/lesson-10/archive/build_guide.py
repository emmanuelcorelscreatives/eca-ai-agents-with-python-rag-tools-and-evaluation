#!/usr/bin/env python3
"""Append Lesson 10 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-03/lesson-10"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson10")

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
## Lesson 10: Clean Extraction from PDF, Markdown, HTML & Tables While Preserving Headings & Provenance

Folder: `stages/stage-03/lesson-10/`

Lesson 9 inventoried the corpus and held back stale, conflicting, restricted, and unlabeled documents. This lesson extracts the documents that remain. The naive extractor flattens markdown, HTML, PDF, and table sources into plain lines and drops the heading path and the source location. The governed extractors return blocks. Each block keeps the source file, the kind, the heading path, the line or page, and the text.

### Setup

```bash
cd stages/stage-03/lesson-10
uv sync
```

### Failure first: the naive extractor

{block('naive/naive_extract.py', 'python')}

The naive script reads every markdown, HTML, and PDF file in `sources`. For a PDF it calls `pdftotext`. Then `flatten` removes HTML tags, strips leading hash marks, and drops table pipes. It prints each remaining line and says that headings and source locations were dropped.

```bash
uv run python naive/naive_extract.py
ls sources
```

{out('uv run python naive/naive_extract.py')}

Four files are extracted. The printer table becomes `Symptom Action`, then `Queued job Cancel that job`. The PDF sentence is split after `multi-factor`. The last line says the extracted text has no heading path and no source location.

### What a block stores

{block('src/doc_extract/extract.py', 'python', 11, 18)}

`_block` returns one dictionary. `source` is the file name. `kind` is `heading`, `paragraph`, or `table`. `heading_path` joins the headings above the block with ` > `. `location` is a line number, a line range, or a page number. `text` is the extracted passage.

### Markdown extraction, line by line

{block('src/doc_extract/extract.py', 'python', 21, 54)}

`extract_markdown` starts with an empty block list and an empty heading list. It reads the file into lines and walks them with an index. If a line starts with a pipe, the extractor treats it as a table. It records the start line, collects the rows, and skips the separator row made of dashes. The first kept row is the header. Each later row becomes `column=value` pairs, joined by semicolons. The location is `lines start-end`.

If a line starts with hash marks, the number of hash marks is the level. The heading list is cut to the parent headings and the new title is appended. That is how `Split Tunneling` becomes `VPN Policy 2027 > Split Tunneling`. A normal non-empty line is a paragraph under the current heading path, and its location is `line`, then the line number.

### HTML extraction, line by line

{block('src/doc_extract/extract.py', 'python', 57, 95)}

HTML uses the standard library parser. When an `h1`, `h2`, `h3`, or `p` tag starts, the parser remembers the tag and the line where it started. When that tag ends, the text is collapsed to single spaces. A heading updates the heading path the same way markdown does, using the number in the tag. A paragraph keeps the current heading path. The location is `line`, then the line where the tag started.

### PDF extraction, line by line

{block('src/doc_extract/extract.py', 'python', 98, 126)}

PDF extraction runs `pdftotext` with `-layout`, then splits the text on the form feed, which is the page break. Page numbers start at 1. The handbook headings are `VPN Client Handbook`, `Install`, and `Connect`. A heading updates the path and records `page`, then the page number. If a paragraph does not end with a period, colon, question mark, or exclamation mark, the next line is joined to it. That joins `approved the multi-factor` and `prompt.` into one sentence on page 2.

### Governed extraction views

```bash
uv run python -m doc_extract.demo --view all
uv run python -m doc_extract.demo --view markdown
uv run python -m doc_extract.demo --view html
uv run python -m doc_extract.demo --view pdf
uv run python -m doc_extract.demo --view table
uv run pytest -v
```

{out('uv run python -m doc_extract.demo --view all')}

The full extraction prints 23 blocks. Every block names its source, its heading path, and its location.

{out('uv run python -m doc_extract.demo --view markdown')}

The markdown view keeps the printer guide headings and paragraphs, and it leaves table rows for the table view. `vpn-policy.md` keeps line 7 for the split tunneling sentence, under `VPN Policy 2027 > Split Tunneling`.

{out('uv run python -m doc_extract.demo --view html')}

`wifi-guide.html` keeps line 9 for the guest network sentence, under `WiFi Guide 2027 > Guest Network`. The HTML tags are gone from the text, but the heading path and the line remain.

{out('uv run python -m doc_extract.demo --view pdf')}

`vpn-client-handbook.pdf` keeps page 1 for install and page 2 for connect. The connection sentence is on page 2, and it is one sentence again.

{out('uv run python -m doc_extract.demo --view table')}

Both table rows are under `Printer Queue Guide > Queue Actions`, and both locations are `lines 7-10`. The column names stay attached to the values.

{out('uv run pytest -v')}

Ten checks pass. They lock the heading path and the source location, so a later change cannot quietly flatten them away.

### Naive extraction vs. governed extraction

| Source | Naive extractor | Governed extractor |
|---|---|---|
| vpn-policy.md | Plain lines, headings dropped | Split tunneling sentence keeps `VPN Policy 2027 > Split Tunneling` and line 7 |
| wifi-guide.html | Tags stripped, headings dropped | Guest network sentence keeps `WiFi Guide 2027 > Guest Network` and line 9 |
| vpn-client-handbook.pdf | Sentence split after multi-factor, page dropped | Connection sentence rejoined and kept on page 2 |
| printer-queue.md | Column names separated from values | Each row keeps `symptom=...; action=...` and lines 7-10 |
"""

md = MD.read_text()
marker = "\n## Lesson 10:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8 and 9.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9 and 10.",
)
link = "- [Lesson 10: Clean Extraction from PDF, Markdown, HTML & Tables While Preserving Headings & Provenance](#lesson-10-clean-extraction-from-pdf-markdown-html--tables-while-preserving-headings--provenance)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 9:")][0]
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
