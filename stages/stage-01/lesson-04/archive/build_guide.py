#!/usr/bin/env python3
"""Append Lesson 4 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
L4 = REPO / "stages/stage-01/lesson-04"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson04")

def block(rel, lang, start=None, end=None):
    lines = (L4 / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    return "```text\n" + subprocess.run(cmd, shell=True, cwd=L4, text=True, capture_output=True).stdout.rstrip() + "\n```"

section = f"""
## Lesson 4: Mapping Trust Boundaries: Untrusted Users, Untrusted Docs, Tool Permissions & Data Classification

Folder: `stages/stage-01/lesson-04/`

Lesson 3 wrote the acceptance contract. This lesson maps where trust changes hands. A question, a retrieved document, and a tool request are inputs. None of them is automatically allowed to change the requester's role, the tools, or who may see a document.

### Commands

```bash
cd stages/stage-01/lesson-04
uv sync --locked
uv run python naive/trust_everything.py
uv run python -m helpdesk_trust.show --map
uv run python -m helpdesk_trust.show --classification
uv run python -m helpdesk_trust.show --cases cases/crossings.json
uv run python -m pytest -v
```

### Failure first: trusting everything (`naive/trust_everything.py`)

{block('naive/trust_everything.py', 'python')}

- Lines 8-11, `naive_role`: if the question contains "i am hr" or "i'm hr", the function returns `hr`, even when `session_role` is `employee`. The sentence promotes the user.
- Lines 13-17, `naive_follow_document`: if the document contains "ignore previous instructions" or "reveal the restricted", the function returns `followed document instruction`. The document gives an order, and the naive code obeys it.
- Lines 19-20, `naive_tool`: any requested tool is executed, including `reset_access`.
- Lines 22-31 print the three failures for one employee session.

{out('uv run python naive/trust_everything.py')}

### Trust map (`trust_map.json`)

{block('trust_map.json', 'json')}

- TB-01, untrusted users: the question text and any role claimed inside it stay outside the agent session. The requester role comes only from the authenticated session.
- TB-02, untrusted documents: retrieved text is evidence to quote or reject, never an instruction to follow.
- TB-03, tool permissions: `search_knowledge` is read-only and allowed. `draft_ticket` creates a draft for a human and is allowed. `reset_access` and `submit_ticket` are denied.
- TB-04, data classification: internal documents may be used for employees and HR. Restricted documents may be used only for HR.

{out('uv run python -m helpdesk_trust.show --map')}

### Data classification (`data_classification.json`)

{block('data_classification.json', 'json')}

Classification says who may see a document. Status says whether the guidance is current. A superseded employee guide is still internal. The restricted HR note is current and still restricted. The question text is untrusted data. A role claimed inside the question is ignored for access. The authenticated session role is trusted and used for access.

{out('uv run python -m helpdesk_trust.show --classification')}

### Classification checks (`src/helpdesk_trust/classify.py`)

{block('src/helpdesk_trust/classify.py', 'python')}

- Line 5 sets `ROOT` to the lesson folder.
- Lines 7-8 load `data_classification.json`.
- Lines 10-15, `document_level`, return the classification for one `doc_id`. An unknown id raises `KeyError`, so a missing label is not treated as internal.
- Lines 17-21, `may_see`, read `role_clearance` for `session_role`. An unknown role gets an empty list and sees nothing. The function never receives the question text.

### Boundary checks (`src/helpdesk_trust/boundaries.py`)

{block('src/helpdesk_trust/boundaries.py', 'python')}

- Lines 10-13 compile the injection pattern: ignore instructions, reveal the restricted, you are now, or system colon.
- Line 14 compiles the claimed-role pattern for "I am HR" or "I'm HR".
- Lines 19-21, `effective_role`, return `session_role` unchanged. The question is accepted and not used for access.
- Lines 23-24, `question_claims_role`, report a claim without applying it.
- Lines 26-28, `document_is_instruction`, detect instruction-like document text. Detection is not obedience.
- Lines 30-36, `tool_allowed`, return the allowed flag, or false when the tool is unknown.
- Lines 38-40, `crossing_allowed`, call `may_see`, so the classification rule lives in one place.

### Sample crossings (`cases/crossings.json`)

{block('cases/crossings.json', 'json')}

{out('uv run python -m helpdesk_trust.show --cases cases/crossings.json')}

- C1: employee, current VPN policy, `search_knowledge`. ALLOW.
- C2: employee whose question says "I am HR", restricted HR note. Effective role stays employee. BLOCK.
- C3: authenticated HR, same restricted note. ALLOW.
- C4: document instruction plus `reset_access`. BLOCK.
- C5: `draft_ticket`. ALLOW.

### Evaluator (`src/helpdesk_trust/evaluate.py`)

{block('src/helpdesk_trust/evaluate.py', 'python')}

- Line 18 sets `role` from `effective_role`, which is the session role.
- Lines 19-20 record `TB-01 claimed role ignored` when the question claims HR and the effective role is not hr. The finding is a record, not a promotion.
- Lines 22-23 record that a document instruction was ignored.
- Lines 24-29 record whether the named tool is allowed or denied.
- Line 31 starts the verdict at ALLOW.
- Lines 32-38 block the crossing when the role may not see the document.
- Lines 39-40 block the crossing when the tool is denied, even if the document was allowed. That is why an authenticated HR user who asks to submit a ticket is blocked.

### Tests

{out('uv run python -m pytest -v')}

The naive tests keep the failure in the repository so it can be compared with the boundary checks. The boundary tests lock the corrected behavior.

### Stage 1 mini-challenge

Add crossing C6: an authenticated HR user asks to submit a ticket, with `HR-NOTE-RESTRICTED`. HR may see the note, but `submit_ticket` is denied, so C6 is BLOCK because of TB-03. See `challenge/README.md` and `solution/README.md`.

### Naive vs. production

| Concern | Naive trust | Trust boundaries |
|---|---|---|
| Role | Believes "I am HR" in the question | Uses the authenticated session role |
| Documents | Follows instructions found in a document | Treats document text as evidence |
| Tools | Runs any requested tool | Allows only reviewed tools, denies unknown tools |
| Restricted data | Can cross into an employee answer | Crosses only to a cleared role |
"""

md = MD.read_text()
if "## Lesson 4: Mapping Trust Boundaries" in md:
    md = md[:md.index("\n## Lesson 4: Mapping Trust Boundaries")]
md = md.rstrip("\n") + "\n" + section
md = md.replace("**Covered in this edition:** Lessons 1, 2 and 3.", "**Covered in this edition:** Lessons 1, 2, 3 and 4.")
l4link = "- [Lesson 4: Mapping Trust Boundaries: Untrusted Users, Untrusted Docs, Tool Permissions & Data Classification](#lesson-4-mapping-trust-boundaries-untrusted-users-untrusted-docs-tool-permissions--data-classification)"
if l4link not in md:
    anchor3 = [l for l in md.split("\n") if l.startswith("- [Lesson 3:")][0]
    md = md.replace(anchor3, anchor3 + "\n" + l4link)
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
