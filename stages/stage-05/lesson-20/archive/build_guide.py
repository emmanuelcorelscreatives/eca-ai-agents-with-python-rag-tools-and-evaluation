#!/usr/bin/env python3
"""Append Lesson 20 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-05/lesson-20"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson20")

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
## Lesson 20: Handling Conflicting Policies, Ambiguous Queries & Clean Abstention

Folder: `stages/stage-05/lesson-20/`

This lesson continues Stage 5, Grounded Generation, Citations & Abstention. It builds on Lessons 18 and 19.

Lessons 18 and 19 checked that a citation names an exact span and that the cited span supports the claim. That is not enough when two retrieved policies disagree, when the question does not say which policy applies, or when no retrieved chunk has verified evidence.

An employee asks `How do staff join the office Wi-Fi?`. The 2025 policy says to join with the shared 2025 password. The 2027 policy says staff sign in with an account and the shared password was retired. A naive answer copies the 2025 sentence and cites `[wifi-staff-2025:0-93]`.

The decision checks four outcomes in order. If the Wi-Fi question does not say staff, visitor, or guest, it asks `Are you staff, or a visitor?`. If the staff question retrieves both staff policies, it withholds the answer and reports a conflict. If the question asks about the guest network and `wifi-guest` is retrieved, it answers with that span. Otherwise it abstains with `I don't have verified evidence.`

The decision in this lab is deterministic. It does not call a language model. Lesson 21 ships the tested citation-verified hybrid RAG engine.

### Setup

```bash
cd stages/stage-05/lesson-20
uv sync
```

### Failure first: the naive answer quotes the stale password

```bash
uv run python -m grounded.demo --view naive --case conflict --role employee
```

{out('uv run python -m grounded.demo --view naive --case conflict --role employee')}

The naive answer copies the stale shared-password sentence. The citation is `[wifi-staff-2025:0-93]`. The citation can be exact and still come from a policy that disagrees with the 2027 guide.

### The retrieved evidence

```bash
uv run python -m grounded.demo --view evidence --case conflict --role employee
```

{out('uv run python -m grounded.demo --view evidence --case conflict --role employee')}

Rank 2 is `wifi-staff`, updated 2027-01-02: the shared password was retired. Rank 4 is `wifi-staff-2025`, updated 2025-03-01: join with the shared 2025 password. Both staff policies are retrieved for the employee.

### The queries and the decision texts, lines 1 to 34

```bash
nl -ba src/grounded/decide.py | sed -n "1,34p"
```

{block('src/grounded/decide.py', 'python', 1, 34)}

Lines 17 to 20 store the conflict, ambiguous, no-evidence, and clear questions. Lines 22 to 24 name `wifi-staff`, `wifi-staff-2025`, and `wifi-guest`. Line 26 is the abstention sentence. Line 27 is the clarifying question.

### The three helpers, lines 75 to 96

```bash
nl -ba src/grounded/decide.py | sed -n "75,96p"
```

{block('src/grounded/decide.py', 'python', 75, 96)}

`query_is_ambiguous` returns true only when the query asks about Wi-Fi, contains join, and does not name staff, visitor, or guest. `conflicting_staff_policies` returns the two staff rows only when both ids are present. `supporting_guest_row` looks for `wifi-guest` only when the question contains guest network.

### The decide function, lines 99 to 140

```bash
nl -ba src/grounded/decide.py | sed -n "99,140p"
```

{block('src/grounded/decide.py', 'python', 99, 140)}

`decide` starts from abstention. If the query is ambiguous, it returns the clarifying question before the conflict check. If both staff policies are retrieved and the query says staff, it withholds the answer and reports conflict. If the guest span supports the question, it answers and cites `wifi-guest`. Otherwise it returns the default abstention.

### Withhold the conflicting answer

```bash
uv run python -m grounded.demo --view decide --case conflict --role employee
```

{out('uv run python -m grounded.demo --view decide --case conflict --role employee')}

Both conflicts are printed. The decision answer is withheld. The decision result is conflict, retrieved policies disagree.

### Ask a clarifying question

```bash
uv run python -m grounded.demo --view decide --case ambiguous --role employee
```

{out('uv run python -m grounded.demo --view decide --case ambiguous --role employee')}

The question `How do I join the Wi-Fi?` does not say staff or visitor. The decision answer is `Are you staff, or a visitor?`. The result is clarify.

### Abstain when there is no verified evidence

```bash
uv run python -m grounded.demo --view decide --case no-evidence --role employee
```

{out('uv run python -m grounded.demo --view decide --case no-evidence --role employee')}

The parking question has no parking evidence. The decision answer is `I don't have verified evidence.` The result is abstain.

### Answer the clear guest-network question

```bash
uv run python -m grounded.demo --view decide --case clear --role employee
```

{out('uv run python -m grounded.demo --view decide --case clear --role employee')}

The decision answer is the guest network sentence. The citation is `[wifi-guest:0-70]`. The result is answer, one retrieved span supports the question.

### Tests

```bash
uv run pytest -v
```

{out('uv run pytest -v')}

Eight tests pass, including the naive stale answer, the conflict, the clarifying question, the parking abstention, the guest answer, and the contractor role, which cannot see the staff policies and therefore abstains.

### Production mapping

A real corpus can disagree in wording that does not share a chunk id, and a newer date can be wrong if the older document is still approved. Do not pick a side in silence when retrieved policies disagree. Keep a clarifying question short, and let an abstention say that there is no verified evidence instead of filling the gap with a fluent guess.
"""

md = MD.read_text()
marker = "\n## Lesson 20:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18 and 19.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19 and 20.",
)
link = "- [Lesson 20: Handling Conflicting Policies, Ambiguous Queries & Clean Abstention](#lesson-20-handling-conflicting-policies-ambiguous-queries--clean-abstention)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 19:")][0]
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
