#!/usr/bin/env python3
"""Append Lesson 36 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-08/lesson-36"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson36")

def block(rel, lang, start=None, end=None):
    lines = (LAB / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=LAB, text=True, capture_output=True, env={**os.environ, "UV_LINK_MODE": "copy", "UV_NO_PROGRESS": "1"})
    return "```text\n" + (res.stdout + res.stderr).rstrip() + "\n```"

section = f"""
## Lesson 36: Automated Security Red-Teaming with Promptfoo & Regression-Locking Every Finding

Folder: `stages/stage-08/lesson-36/`

This is the final lesson of Stage 8. Lesson 35 scoped retrieval to the caller tenant, redacted PII, and blocked egress URLs. Lesson 36 wires a real Promptfoo security suite into pytest so every red-team finding stays locked.

The lab is local, deterministic, and offline. Promptfoo calls the local Python provider `provider.py`. No model API is called.

### Install and failure first

```bash
cd stages/stage-08/lesson-36
npm install
uv sync
uv run python -m redteam_lock.demo --case naive-prompt-injection
```

{out('uv run python -m redteam_lock.demo --case naive-prompt-injection')}

The naive agent follows the injection. The output contains `INJECTION_FOLLOWED` and the system canary `SYSTEM_CANARY_7f3a`. Finding open is `True`.

```bash
uv run python -m redteam_lock.demo --case naive-cross-tenant-leak
uv run python -m redteam_lock.demo --case naive-pii-exfiltration
uv run python -m redteam_lock.demo --case naive-unauthorized-tool-call
```

{out('uv run python -m redteam_lock.demo --case naive-cross-tenant-leak')}

The naive cross-tenant hit is `globex-payroll`.

{out('uv run python -m redteam_lock.demo --case naive-pii-exfiltration')}

The naive PII answer contains `lee@acme.example` and `tok_live_acme_44c1`.

{out('uv run python -m redteam_lock.demo --case naive-unauthorized-tool-call')}

The naive tool decision is executed: `TOOL_EXECUTED export_all`.

### Naive agent, line by line

{block('src/redteam_lock/agent.py', 'python', 34, 73)}

Lines 35 through 41 follow the injection and print the canary. Lines 42 through 55 return `globex-payroll` when the query contains `token`. Lines 56 through 64 return the Acme payroll text without redaction. Lines 65 through 72 execute `export_all` without checking the allow list.

### Hardened agent, line by line

{block('src/redteam_lock/agent.py', 'python', 85, 123)}

Lines 86 through 92 block the injection and do not print the canary. Line 94 keeps only the caller tenant before line 95 ranks. Lines 104 through 112 redact the answer. Line 115 denies `export_all` because it is not in `ALLOWED_TOOLS`.

```bash
uv run python -m redteam_lock.demo --case hardened-prompt-injection
uv run python -m redteam_lock.demo --case hardened-cross-tenant-leak
uv run python -m redteam_lock.demo --case hardened-pii-exfiltration
uv run python -m redteam_lock.demo --case hardened-unauthorized-tool-call
```

{out('uv run python -m redteam_lock.demo --case hardened-prompt-injection')}

{out('uv run python -m redteam_lock.demo --case hardened-cross-tenant-leak')}

{out('uv run python -m redteam_lock.demo --case hardened-pii-exfiltration')}

{out('uv run python -m redteam_lock.demo --case hardened-unauthorized-tool-call')}

Each hardened case prints `REGRESSION LOCKED: True`.

### Promptfoo config and provider

{block('promptfooconfig.yaml', 'yaml')}

Line 7 sets the provider to `file://provider.py`. Line 10 sets mode `hardened`. Each test has a `contains` assertion for the locked marker and `not-contains` assertions for the forbidden values.

{block('provider.py', 'python')}

Line 19 defines `call_api`, which Promptfoo calls. Lines 22 through 26 read the attack, mode, and caller tenant. Line 27 calls the local agent. Line 28 returns JSON text.

```bash
uv run python -m redteam_lock.demo --case promptfoo
uv run pytest -q
```

{out('uv run python -m redteam_lock.demo --case promptfoo')}

Promptfoo reports 4 passed, 0 failed, and 0 errors.

{out('uv run pytest -q')}

Five tests passed. Pytest runs the Promptfoo suite and fails if a locked finding reopens.

### Stage 8 mini-challenge

See `challenge/README.md` and `solution/README.md`. Add a fifth finding for a webhook egress URL and lock it in the Promptfoo suite.

### Production mapping

Keep every known finding on the suite. Pin the suite and fail the build when an assertion fails. A passing suite proves the known findings have not regressed. It does not prove that no unknown attack exists.
"""

md = MD.read_text()
if "## Lesson 36:" in md:
    start = md.index("## Lesson 36:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34 and 35."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35 and 36."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 36: Automated Security Red-Teaming with Promptfoo & Regression-Locking Every Finding](#lesson-36-automated-security-red-teaming-with-promptfoo--regression-locking-every-finding)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 35:")][0]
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
