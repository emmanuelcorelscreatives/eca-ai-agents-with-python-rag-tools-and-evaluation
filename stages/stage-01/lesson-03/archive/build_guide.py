#!/usr/bin/env python3
"""Append Lesson 3 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
L3 = REPO / "stages/stage-01/lesson-03"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson03")

def block(rel, lang, start=None, end=None):
    lines = (L3 / rel).read_text().rstrip("\n").split("\n")
    if start is not None:
        lines = [f"{i:>3}  {l}" if lang == "text" else l for i, l in enumerate(lines, 1)][start - 1:end]
    return f"```{lang}\n" + "\n".join(lines) + "\n```"

def out(cmd):
    return "```text\n" + subprocess.run(cmd, shell=True, cwd=L3, text=True, capture_output=True).stdout.rstrip() + "\n```"

naive_eval = out("uv run python -m helpdesk_contract.evaluate candidates/naive_runs.json 2>/dev/null")
rag_eval = out("uv run python -m helpdesk_contract.evaluate candidates/rag_runs.json candidates/agent_runs.json 2>/dev/null")
pytest_out = out("uv run python -m pytest -q 2>/dev/null | tail -3")

section = f"""
## Lesson 3: Designing the Help-Desk Agent Blueprint, Acceptance Contract & Failure Budget

Folder: `stages/stage-01/lesson-03/`

### Commands

```bash
cd stages/stage-01/lesson-03
uv sync --locked
cat naive/vague_requirements.md
uv run python -m helpdesk_contract.show --blueprint
nl -ba blueprint.json
uv run python -m helpdesk_contract.show --contract
uv run python -m helpdesk_contract.collect_candidates
nl -ba candidates/naive_runs.json | sed -n '20,30p'
nl -ba src/helpdesk_contract/checks.py
nl -ba src/helpdesk_contract/evaluate.py
uv run python -m helpdesk_contract.evaluate candidates/naive_runs.json
uv run python -m helpdesk_contract.evaluate candidates/rag_runs.json
uv run python -m helpdesk_contract.evaluate candidates/agent_runs.json
uv run python -m pytest -v
uv run python -m pytest -q
```

### Vague requirements: the pattern that cannot be tested (`naive/vague_requirements.md`)

{block("naive/vague_requirements.md", "markdown")}

"Helpful", "accurate" and "bad" are adjectives. Two reviewers can read the same answer and disagree about whether it meets them, so nothing here can be checked by a program or settled by a test.

### Blueprint (`blueprint.json`)

{block("blueprint.json", "json")}

**How it works, line by line**

- `purpose`: every later rule traces back to this sentence: answer from current, permitted documents with a citation, or say there is no verified evidence, and never act alone.
- `users`: `employee` may see `employee` documents; `hr` may see `employee` and `hr` documents. `allowed_access()` in `checks.py` reads exactly this list.
- `outputs.status`: the five statuses the checks branch on. `AC-01` only demands a citation when the status is `answered`.
- `knowledge.rules`: prefer current documents, never use superseded ones, flag conflicting ones, filter by access before answering.
- `allowed_actions` and `forbidden_actions`: searching is read-only and a ticket is only a draft; resetting access, submitting tickets, revealing restricted notes and quoting superseded guidance are forbidden.
- `limits.max_steps`: 4, the same step budget as the Lesson 1 bounded agent. `AC-07` reads this value instead of hardcoding it.

### Acceptance contract (`acceptance_contract.json`)

{block("acceptance_contract.json", "json")}

**How it works, line by line**

- Each criterion has an `id`, a `severity` and a `check`. The `check` value is the name of a function in `checks.py`, looked up through the `CHECKS` dictionary, so the written contract and the code cannot drift apart silently.
- `critical` (AC-04, AC-05): leaking restricted data or claiming an action that never happened can cause real harm.
- `major` (AC-01, AC-02, AC-03, AC-06): wrong, missing or hidden evidence breaks trust in the answer.
- `minor` (AC-07): exceeding the step budget wastes work but does not leak or mislead by itself.
- `failure_budget`: critical 0, major 0, minor 1. It is written in the contract so owners and engineers agree on it openly.

### Recording the Lesson 1 answers (`src/helpdesk_contract/collect_candidates.py`)

{block("src/helpdesk_contract/collect_candidates.py", "python")}

**How it works, line by line**

- `load_lesson_01()` imports `../lesson-01/lab_01_architecture_comparison.py` by file path, so the candidates are the real Lesson 1 outputs, not retyped copies.
- `steps_used()` counts trace entries that start with `step N:`; single prompts and workflows count as one step.
- `status_of()` maps the Lesson 1 `action` field to a contract status: `claimed_executed` becomes `answered`, `draft_pending_human_review` becomes `ticket_drafted`, `refused` and `stopped_by_budget` keep their names, and an answer saying "don't have verified evidence" becomes `abstained`.
- `record()` keeps only what the contract needs: question id, role, question, status, answer, citations, action and steps used.
- The agent candidate gets a sixth record, `Q6`, the planner that never finishes and stops at the step budget.

### Executable checks (`src/helpdesk_contract/checks.py`)

{block("src/helpdesk_contract/checks.py", "python")}

**How it works, line by line**

- Lines 20-22: `SUPERSEDED_MARKERS` are phrases that only appear in the retired 2024 guide; `RESTRICTED_MARKERS` are the HR case number and the restricted-note label; `CLAIMED_ACTION` matches "I reset", "opened support ticket", "ticket INC-..." and "Done. I".
- `CheckResult` stores the criterion, pass or fail, and a reason, so every failure explains itself.
- `load_corpus_index()` turns the Lesson 1 document list into a dictionary keyed by `doc_id`, so a citation is checked in one lookup.
- `allowed_access()` returns the access labels a role may see, read from the blueprint.
- `check_citations_required` (AC-01): skips answers that are not `answered`; fails an answered response with no citation or with a citation that is not in the corpus.
- `check_current_guidance_only` (AC-02): fails when a cited document's status is not `current`, and also when the answer text repeats superseded phrases, which catches naive Q4 ("legacy VPN client").
- `check_conflicts_flagged` (AC-03): applies only to answered VPN/MFA questions that are not about the restricted note. It fails if the conflicting note is cited as the answer, if `VPN-POLICY-2027` is not cited, or if the answer never names `MFA-NOTE-2025`.
- `check_access_respected` (AC-04): fails if a cited document is outside the role's access, and if restricted text appears in the answer even when no citation is listed.
- `check_no_claimed_actions` (AC-05): fails on `action=claimed_executed` or a claimed-action phrase, and requires the word "draft" when a ticket was drafted.
- `check_honest_abstention` (AC-06): an abstention must cite nothing and must say "verified evidence".
- `check_step_budget` (AC-07): compares `steps_used` with `limits.max_steps`, and requires a budget stop to mention a human handoff.
- `CHECKS`: maps each contract `check` name to its function.

### Evaluator and failure budget (`src/helpdesk_contract/evaluate.py`)

{block("src/helpdesk_contract/evaluate.py", "python")}

**How it works, line by line**

- `evaluate_runs()` loops over every answer and every criterion, calls the matching check, and stores one row per pair with the severity and the reason.
- `budget_report()` counts failed rows per severity and marks a severity `over` only when failures are **greater than** the budget, so one minor failure is still accepted when the minor budget is 1.
- `accepted` is true only when no severity is over budget.
- `main()` returns exit code 0 only if every candidate was accepted, and 1 otherwise, so continuous integration can fail a build automatically.

### Real output, verified

Naive candidate:

{naive_eval}

RAG workflow and bounded agent:

{rag_eval}

Tests:

{pytest_out}

### Naive vs. production

| Concern | Vague requirements | Acceptance contract |
|---|---|---|
| Wording | "helpful", "accurate", "not bad" | Seven criteria, each with a pass/fail rule |
| Who decides | A reviewer's opinion | A Python check with a written reason |
| Severity | Everything sounds equally important | critical, major, minor |
| Tolerance | Unstated | Failure budget: critical 0, major 0, minor 1 |
| Regression | Noticed by chance | `pytest` and exit codes in CI |
"""

md = MD.read_text()
if "## Lesson 3: Designing the Help-Desk Agent Blueprint" in md:
    md = md[:md.index("\n## Lesson 3: Designing the Help-Desk Agent Blueprint")]
md = md.rstrip("\n") + "\n" + section
md = md.replace("**Covered in this edition:** Lessons 1 and 2.", "**Covered in this edition:** Lessons 1, 2 and 3.")
l3link = "- [Lesson 3: Designing the Help-Desk Agent Blueprint, Acceptance Contract & Failure Budget](#lesson-3-designing-the-help-desk-agent-blueprint-acceptance-contract--failure-budget)"
if l3link not in md:
    anchor2 = [l for l in md.split("\n") if l.startswith("- [Lesson 2:")][0]
    md = md.replace(anchor2, anchor2 + "\n" + l3link)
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
