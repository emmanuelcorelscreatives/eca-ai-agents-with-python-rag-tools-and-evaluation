#!/usr/bin/env python3
"""Append Lesson 18 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-05/lesson-18"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson18")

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
## Lesson 18: Grounded Prompting: Enforcing Span-Level Citations Tied to Retrieved Chunk IDs

Folder: `stages/stage-05/lesson-18/`

This lesson opens Stage 5, Grounded Generation, Citations & Abstention. It builds on the Lesson 17 retrieval result, where multi-query fusion put `laptop-loaner` first for the contractor question `Can a contractor borrow a spare computer?`.

A fluent answer can still be ungrounded. The naive answer says `Yes, a contractor can borrow a spare computer from the help desk.` It has no citation and no span. A reader cannot tell whether that sentence came from the loaner rule, from the help desk log, or from nowhere.

The grounded format has three written lines. The answer is one sentence copied from a retrieved chunk. The citation names the chunk ID and the character offsets, in the form `[chunk_id:start-end]`. The span is the exact characters from that chunk between those offsets. Start is inclusive, and end is exclusive. The quoted span must equal `text[start:end]`, and the answer must equal the cited span.

The generator in this lab is deterministic. It does not call a language model. A production system would send the grounded prompt to a model, then still parse and check the citation before showing the answer. Lesson 19 adds a verifier that rejects a citation whose span does not support the claim.

### Setup

```bash
cd stages/stage-05/lesson-18
uv sync
```

### The retrieved context

```bash
uv run python -m grounded.demo --view context --role contractor
```

{out('uv run python -m grounded.demo --view context --role contractor')}

Context 1 is `laptop-loaner`, 76 characters, reciprocal rank fusion 0.0328. Its text is `Temporary workers receive loaner laptops only after signing equipment forms.` Offsets 0 to 76 cover that whole sentence. Context 2 is `laptop-request-log`, which says the help desk logs contractor requests for a spare computer. The context result says `laptop-loaner` is the first retrieved chunk.

### Failure first: a fluent answer with no citation

```bash
uv run python -m grounded.demo --view ungrounded --role contractor
```

{out('uv run python -m grounded.demo --view ungrounded --role contractor')}

The ungrounded answer says yes, a contractor can borrow a spare computer from the help desk. The citation is none, and the span is none. The ungrounded result says the answer has no chunk id and no span.

### The citation module, lines 1 to 28

```bash
nl -ba src/grounded/citations.py | sed -n "1,28p"
```

{block('src/grounded/citations.py', 'python', 1, 28)}

The docstring says Lesson 17 retrieved `laptop-loaner`, and this lesson formats the answer so every claim points at an exact span inside a retrieved chunk. A citation looks like `[chunk_id:start-end]`. Start is inclusive and end is exclusive, counted in characters of that chunk text. The quoted span must equal the text from start up to end.

`CITATION_RE` matches a bracketed chunk ID, a colon, a start, a hyphen, and an end. `CHUNK_ONLY_RE` matches a bracketed chunk ID with no offsets, which is the chunk-level citation this lesson rejects. `UNGROUNDED_ANSWER` is the fluent sentence that has no citation.

### The grounded prompt

```bash
uv run python -m grounded.demo --view prompt --role contractor
```

{out('uv run python -m grounded.demo --view prompt --role contractor')}

The prompt says answer the question using only the retrieved chunks. It then writes the format: an answer copied from a retrieved chunk, a citation `[<chunk_id>:<start>-<end>]`, and the exact span. Rule 1 says the chunk ID must be one of the retrieved chunk IDs. Rule 2 says start and end are character offsets, and end is exclusive. Rule 3 says the span must equal the chunk text from start up to, but not including, end. Rule 4 says the answer must equal the span, and must not add a claim the span does not state. Rule 5 says if no retrieved span supports an answer, do not invent one.

### Building the grounded citation, lines 56 to 72

```bash
nl -ba src/grounded/citations.py | sed -n "56,72p"
```

{block('src/grounded/citations.py', 'python', 56, 72)}

`format_citation` joins the chunk ID, the start, and the end into the bracket form. `grounded_answer` loads the retrieved context, finds the row whose chunk ID is `laptop-loaner`, and sets start to 0 and end to the length of that text. The span is the chunk text from start to end. The returned record stores the answer, the citation, the span, the chunk ID, and both offsets. Because the answer is the span, the sentence cannot drift away from the cited characters.

### The grounded answer

```bash
uv run python -m grounded.demo --view grounded --role contractor
```

{out('uv run python -m grounded.demo --view grounded --role contractor')}

The grounded answer is the policy sentence. The grounded citation is `[laptop-loaner:0-76]`. The grounded span is the same policy sentence. The grounded result says that citation quotes `laptop-loaner` characters 0 to 76.

### The span checker, lines 90 to 147

```bash
nl -ba src/grounded/citations.py | sed -n "90,118p"
nl -ba src/grounded/citations.py | sed -n "120,147p"
```

{block('src/grounded/citations.py', 'python', 90, 147)}

`check_answer` collects the retrieved chunk IDs and starts the result as rejected. Check 1 asks whether the citation is missing. If the citation is empty or none, the reason is ungrounded answer, no citation. Check 2 asks whether the citation names a chunk only, with no offsets, or whether the citation is not the bracket form with a start and an end. Check 3 asks whether that chunk ID is in the retrieved context. Check 4 reads the chunk text, rejects offsets outside that text, and compares the quoted span with the exact slice. Check 5 compares the answer with the cited span. Only when all five checks pass does the status become grounded.

### Validate the grounded answer

```bash
uv run python -m grounded.demo --view validate --role contractor
```

{out('uv run python -m grounded.demo --view validate --role contractor')}

Check 1 says the citation is present. Check 2 says start equals 0 and end equals 76. Check 3 says `laptop-loaner` is in the retrieved context. Check 4 says the quoted span equals the chunk text at those offsets. Check 5 says the answer equals the cited span. The validate result says grounded, citation points at an exact span in a retrieved chunk.

### Reject a chunk-only citation

```bash
uv run python -m grounded.demo --view reject --case chunk-only --role contractor
```

{out('uv run python -m grounded.demo --view reject --case chunk-only --role contractor')}

The answer and the span are the policy sentence, but the citation is `[laptop-loaner]` with no offsets. Check 2 says the span offsets are missing. The reject result says rejected, chunk-level citation has no span offsets.

### Reject a citation to the wrong chunk

```bash
uv run python -m grounded.demo --view reject --case wrong-chunk --role contractor
```

{out('uv run python -m grounded.demo --view reject --case wrong-chunk --role contractor')}

The answer is still the policy sentence. The citation is `[laptop-request-log:0-69]`, and the span is the help desk log sentence. Checks 1 through 4 pass, because that span really is the log text. Check 5 says the answer is not the cited span. The reject result says rejected, answer is not supported by the cited span.

### Reject offsets that do not match the quoted span

```bash
uv run python -m grounded.demo --view reject --case bad-offsets --role contractor
```

{out('uv run python -m grounded.demo --view reject --case bad-offsets --role contractor')}

The bad offsets case cites `[laptop-loaner:0-20]` and quotes the whole policy sentence. Check 4 says the quoted span does not equal the chunk text at those offsets. The slice from 0 to 20 is `Temporary workers re`. The reject result says rejected, quoted span does not match the cited offsets.

### Tests

```bash
uv run pytest -v
```

{out('uv run pytest -v')}

Eight tests pass, including the retrieved context, the ungrounded answer, the grounded citation, the chunk-only citation, the wrong chunk, the bad offsets, and a citation to `laptop-admin-stock`, which the contractor context did not retrieve.

### Production mapping

A real model can follow the prompt and still invent a citation, shift an offset by a few characters, or quote a span that is close to the answer but not the same sentence. The format is necessary, and it is not the whole defense. Keep the retrieved chunk IDs beside the answer, store the start and end offsets, and check the slice before a user sees it. Character offsets depend on the exact stored text. If a later step trims spaces or changes punctuation, the same offsets can point at a different span. Check the citation against the chunk text that was actually retrieved. Lesson 19 goes further and rejects a citation that does not support the claim, even when the offsets are well formed.
"""

md = MD.read_text()
marker = "\n## Lesson 18:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 and 17.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 and 18.",
)
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 and 18.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 and 18.",
)
link = "- [Lesson 18: Grounded Prompting: Enforcing Span-Level Citations Tied to Retrieved Chunk IDs](#lesson-18-grounded-prompting-enforcing-span-level-citations-tied-to-retrieved-chunk-ids)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 17:")][0]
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
