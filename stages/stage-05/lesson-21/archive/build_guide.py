#!/usr/bin/env python3
"""Append Lesson 21 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-05/lesson-21"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson21")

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
## Lesson 21: Milestone 2 — Shipping a Tested, Citation-Verified Hybrid RAG Engine

Folder: `stages/stage-05/lesson-21/`

This lesson closes Stage 5. It brings together Stages 4 and 5: hybrid retrieval, access control and freshness, reranking, query rewriting, span-level citations, automated verification, and conflict and abstention handling.

A contractor asks `Can a contractor borrow a spare computer?`. The naive engine skips the rewrite, reranks the original wording, and copies the top chunk. That chunk says contractor requests for a spare computer are logged by the help desk, and the citation is `[laptop-request-log:0-69]`. The loaner rule is `Temporary workers receive loaner laptops only after signing equipment forms.`

The engine runs in this order: rewrite when the replacement table applies, filter by role before ranking, hybrid retrieval with reciprocal rank fusion and a freshness boost, rerank the top five candidates, decide, and verify any answer. The decision starts from abstention. Ambiguity comes first, then conflict, then a supported span. If verification fails, the answer is withheld.

The engine in this lab is deterministic. It does not call a language model.

### Setup

```bash
cd stages/stage-05/lesson-21
uv sync
```

### Failure first: the naive engine copies the top reranked chunk

```bash
uv run python -m grounded.demo --view naive --case loaner --role contractor
```

{out('uv run python -m grounded.demo --view naive --case loaner --role contractor')}

The naive answer is the help-desk log line. The citation is `[laptop-request-log:0-69]`. The citation is exact, and it does not state the loaner rule.

```bash
uv run python -m grounded.demo --view naive --case conflict --role employee
```

{out('uv run python -m grounded.demo --view naive --case conflict --role employee')}

After reranking, rank 1 is `wifi-staff-2025`. The naive answer quotes the shared 2025 password and cites `[wifi-staff-2025:0-93]`.

### The pipeline trace

```bash
uv run python -m grounded.demo --view pipeline --case loaner --role contractor
```

{out('uv run python -m grounded.demo --view pipeline --case loaner --role contractor')}

The rewrite applies three replacements. The search query is `Can a temporary worker receive a loaner laptop?`. Access reports 9 of 13 chunks eligible. After reranking, rank 1 is `laptop-loaner`.

### The queries, cases, and support phrases

```bash
nl -ba src/grounded/engine.py | sed -n "32,55p"
```

{block('src/grounded/engine.py', 'python', 32, 55)}

Lines 32 to 37 store the loaner, conflict, ambiguous, no-evidence, clear, and stock-list questions. Lines 39 and 40 name `laptop-loaner` and `laptop-admin-stock`. The support phrases require the loaner span to contain both the loaner laptops and the equipment-form condition.

### The pipeline function, lines 67 to 98

```bash
nl -ba src/grounded/engine.py | sed -n "67,98p"
```

{block('src/grounded/engine.py', 'python', 67, 98)}

`pipeline` rewrites the question when replacements apply, unless rewrite is disabled. `retrieve` filters by role before BM25 and dense scoring, fuses the lists, and applies freshness. The top five candidates are reranked with the search query that was actually retrieved.

### The naive engine and the question helpers

```bash
nl -ba src/grounded/engine.py | sed -n "101,133p"
```

{block('src/grounded/engine.py', 'python', 101, 133)}

`naive_engine` calls the pipeline with rewrite disabled and copies the first reranked row. `asks_loaner` returns false when the query mentions a stock list, because that question also contains the words loaner laptop.

### verify_answer, lines 136 to 158

```bash
nl -ba src/grounded/engine.py | sed -n "136,158p"
```

{block('src/grounded/engine.py', 'python', 136, 158)}

`verify_answer` runs the Lesson 18 structural check first. If that passes, it checks that every required support phrase is present in the span. Only then is the status supported.

### decide_from_rows

```bash
nl -ba src/grounded/engine.py | sed -n "161,226p"
```

{block('src/grounded/engine.py', 'python', 161, 226)}

The decision starts from abstention. An ambiguous Wi-Fi question returns the clarifying question. Both staff policies, on a staff question, withhold the answer. A supported guest, loaner, or stock-list span is verified before it is returned as an answer.

### The loaner answer

```bash
uv run python -m grounded.demo --view engine --case loaner --role contractor
```

{out('uv run python -m grounded.demo --view engine --case loaner --role contractor')}

The engine answer is the loaner rule. The citation is `[laptop-loaner:0-76]`. Verification is supported.

### The conflict decision

```bash
uv run python -m grounded.demo --view engine --case conflict --role employee
```

{out('uv run python -m grounded.demo --view engine --case conflict --role employee')}

Both staff policies are printed. The answer is withheld. The result is conflict, retrieved policies disagree.

### Clarify, abstain, and answer

```bash
uv run python -m grounded.demo --view engine --case ambiguous --role employee
uv run python -m grounded.demo --view engine --case no-evidence --role employee
uv run python -m grounded.demo --view engine --case clear --role employee
```

{out('uv run python -m grounded.demo --view engine --case ambiguous --role employee')}

{out('uv run python -m grounded.demo --view engine --case no-evidence --role employee')}

{out('uv run python -m grounded.demo --view engine --case clear --role employee')}

The ambiguous question asks `Are you staff, or a visitor?`. The parking question abstains with `I don't have verified evidence.`. The guest network question is answered and cited as `[wifi-guest:0-70]`.

### Stage 5 mini-challenge: the admin stock list

```bash
uv run python -m grounded.demo --view engine --case stock --role employee
uv run python -m grounded.demo --view engine --case stock --role admin
```

{out('uv run python -m grounded.demo --view engine --case stock --role employee')}

{out('uv run python -m grounded.demo --view engine --case stock --role admin')}

As an employee, `laptop-admin-stock` is not eligible, and the engine abstains. As an admin, the engine answers with `[laptop-admin-stock:0-82]`, and verification is supported. The challenge and solution are in `challenge/` and `solution/`.

### Tests

```bash
uv run pytest -v
```

{out('uv run pytest -v')}

Ten tests pass, covering the naive failures, the rewrite, the conflict, the contractor access filter, the clarifying question, the parking abstention, the guest answer, and both stock-list roles.

### Production mapping

A production engine may use a model for rewriting and drafting, and a learned cross-encoder for reranking. Keep the order. Filter by role before ranking. Do not treat the top score as permission to answer. Verify the citation after the draft, and keep conflict, clarification, and abstention as explicit outcomes.
"""

md = MD.read_text()
marker = "\n## Lesson 21:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19 and 20.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20 and 21.",
)
link = "- [Lesson 21: Milestone 2 — Shipping a Tested, Citation-Verified Hybrid RAG Engine](#lesson-21-milestone-2--shipping-a-tested-citation-verified-hybrid-rag-engine)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 20:")][0]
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
