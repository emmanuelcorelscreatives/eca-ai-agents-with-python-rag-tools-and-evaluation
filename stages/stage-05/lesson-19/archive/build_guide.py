#!/usr/bin/env python3
"""Append Lesson 19 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-05/lesson-19"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson19")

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
## Lesson 19: Automated Citation Verification & Catching Unsupported Claims Before They Reach Users

Folder: `stages/stage-05/lesson-19/`

This lesson continues Stage 5, Grounded Generation, Citations & Abstention. It builds on the Lesson 18 span-level citations.

Lesson 18 checked that a citation names a retrieved chunk and an exact span, and that the answer equals that span. A citation can pass those checks and still fail to support the claim. The contractor asks `Can a contractor borrow a spare computer?`. The help desk log says `Contractor requests for a spare computer are logged by the help desk.` That sentence can be cited exactly and still not say whether a contractor can borrow a spare computer.

The verifier runs the Lesson 18 checks first. If they pass, it asks whether the cited span supports the contractor question. For this question, the span must include `loaner laptops` and the condition `only after signing equipment forms`.

The verifier in this lab is deterministic. It does not call a language model. Lesson 20 handles conflicting policies, ambiguous queries, and abstention.

### Setup

```bash
cd stages/stage-05/lesson-19
uv sync
```

### The Lesson 18 grounded answer

```bash
uv run python -m grounded.demo --view grounded --role contractor
```

{out('uv run python -m grounded.demo --view grounded --role contractor')}

The grounded answer is the policy sentence. The citation is `[laptop-loaner:0-76]`. All five Lesson 18 checks pass, and the Lesson 18 result says grounded.

### Failure first: Lesson 18 accepts the help desk log

```bash
uv run python -m grounded.demo --view structural --case log-span --role contractor
```

{out('uv run python -m grounded.demo --view structural --case log-span --role contractor')}

The candidate answer and span are the help desk log sentence. The citation is `[laptop-request-log:0-69]`. All five Lesson 18 checks pass, and the Lesson 18 result says grounded. That result is correct about the format and wrong about support. The log does not say whether a contractor can borrow a spare computer.

### The verifier module, lines 1 to 34

```bash
nl -ba src/grounded/verify.py | sed -n "1,34p"
```

{block('src/grounded/verify.py', 'python', 1, 34)}

The docstring says a citation can pass the Lesson 18 checks and still fail to support the claim. `REQUIRED_SUPPORT` is the pair of phrases `loaner laptops` and `only after signing equipment forms`. Those two phrases are the support rule for this question.

### A partial span also passes Lesson 18

```bash
uv run python -m grounded.demo --view structural --case partial-span --role contractor
```

{out('uv run python -m grounded.demo --view structural --case partial-span --role contractor')}

The candidate answer and span are `Temporary workers receive loaner laptops`. The citation is `[laptop-loaner:0-40]`. The five checks pass because that slice really is the first 40 characters, and the answer equals that slice. The quote is exact, and the condition is gone.

### The support check, lines 62 to 102

```bash
nl -ba src/grounded/verify.py | sed -n "62,102p"
```

{block('src/grounded/verify.py', 'python', 62, 102)}

`support_gaps` walks the required support phrases and returns the phrases missing from the span. `verify_citation` calls the Lesson 18 checker. If that status is not grounded, it keeps the rejection. Otherwise it asks for the missing phrases. If any phrase is missing, the reason is cited span does not support the claim. Only when no required phrase is missing does the status become supported.

### Verify the supported policy span

```bash
uv run python -m grounded.demo --view verify --case supported --role contractor
```

{out('uv run python -m grounded.demo --view verify --case supported --role contractor')}

The Lesson 18 checks passed. Verify support says the cited span states the loaner rule and the equipment-form condition. The verify result says supported, citation supports the claim.

### Reject the help desk log

```bash
uv run python -m grounded.demo --view verify --case log-span --role contractor
```

{out('uv run python -m grounded.demo --view verify --case log-span --role contractor')}

The Lesson 18 checks passed. The missing phrases are `loaner laptops` and `only after signing equipment forms`. The verify result says rejected, cited span does not support the claim.

### Reject the partial span that drops the condition

```bash
uv run python -m grounded.demo --view verify --case partial-span --role contractor
```

{out('uv run python -m grounded.demo --view verify --case partial-span --role contractor')}

The partial span cites `[laptop-loaner:0-40]`. The missing phrase is `only after signing equipment forms`. The verify result says rejected, cited span does not support the claim.

### Reject an unrelated wireless span

```bash
uv run python -m grounded.demo --view verify --case wifi-span --role contractor
```

{out('uv run python -m grounded.demo --view verify --case wifi-span --role contractor')}

The wifi candidate cites `[wifi-visitor:0-94]`. The Lesson 18 checks passed, and the verifier rejects it because both required phrases are missing.

### Tests

```bash
uv run pytest -v
```

{out('uv run pytest -v')}

Eight tests pass, including the supported policy span, the Lesson 18 acceptance of the log span and the partial span, the verifier rejection of those spans, the wifi span, and a bad offset case that Lesson 18 already rejects.

### Production mapping

A phrase check is a clear rule for this lab, and a real claim can be supported by a paraphrase that does not repeat the policy words. A production verifier often compares the claim with the cited span using a model or an entailment check, and still keeps the Lesson 18 structural checks in front of that comparison. Keep the question, the answer, the citation, and the span together, and reject the answer before a user sees it when the span does not support the claim. A span can be exact and still omit a condition, an exception, or a negation.
"""

md = MD.read_text()
marker = "\n## Lesson 19:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 and 18.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 and 19.",
)
link = "- [Lesson 19: Automated Citation Verification & Catching Unsupported Claims Before They Reach Users](#lesson-19-automated-citation-verification--catching-unsupported-claims-before-they-reach-users)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 18:")][0]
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
