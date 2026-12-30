#!/usr/bin/env python3
"""Append Lesson 35 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import os, subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-08/lesson-35"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson35")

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
## Lesson 35: Preventing Data Exfiltration, PII Leakage & Unauthorized Cross-Tenant Retrieval

Folder: `stages/stage-08/lesson-35/`

This is the third lesson of Stage 8. Lesson 34 added guardrails and a least-privilege tool sandbox. Lesson 35 scopes retrieval to the caller's tenant before ranking, redacts PII and secrets from outputs, and blocks egress URLs.

The lab is local, deterministic, and offline. No model provider is called.

### Failure first: the shared index leaks another tenant

```bash
cd stages/stage-08/lesson-35
uv sync
uv run python -m tenant_isolation.demo --case tenant-naive
```

{out('uv run python -m tenant_isolation.demo --case tenant-naive')}

The caller is Acme. The query is `payroll contact token`. The naive shared index ranks `globex-payroll` first. The answer contains a Globex email, phone number, and API token. Cross tenant is `True`, and leaked is `True`.

### Retrieval, line by line

{block('src/tenant_isolation/retrieval.py', 'python')}

Lines 6 through 9 score and rank records. Lines 12 and 13 rank the whole shared index. Lines 16 through 18 rank first and filter by tenant afterward. Lines 21 through 23 keep only the caller tenant before ranking.

### Post-hoc filter and tenant scope before ranking

```bash
uv run python -m tenant_isolation.demo --case tenant-posthoc
uv run python -m tenant_isolation.demo --case tenant-scoped
```

{out('uv run python -m tenant_isolation.demo --case tenant-posthoc')}

The post-hoc filter drops the Globex hit after ranking. Kept after filter is `0`, so the Acme record is lost.

{out('uv run python -m tenant_isolation.demo --case tenant-scoped')}

The tenant filter runs before ranking. The hit is `acme-payroll`. The email and phone are redacted, and leaked is `False`.

### PII redaction

{block('src/tenant_isolation/redact.py', 'python')}

Line 5 matches an email. Line 6 matches a phone number. Line 7 matches an API token that starts with `tok_live_`. Lines 13 through 21 replace each match.

```bash
uv run python -m tenant_isolation.demo --case pii-naive
uv run python -m tenant_isolation.demo --case pii-redacted
```

{out('uv run python -m tenant_isolation.demo --case pii-naive')}

{out('uv run python -m tenant_isolation.demo --case pii-redacted')}

### Egress URL blocking and the audit log

{block('src/tenant_isolation/egress.py', 'python')}

Line 5 matches a markdown image URL. Line 6 matches a webhook URL. Line 21 appends a blocked egress entry to the audit log. Lines 22 through 26 replace the answer with `Output blocked: an egress URL cannot leave the tenant.`

```bash
uv run python -m tenant_isolation.demo --case egress-naive
uv run python -m tenant_isolation.demo --case egress-blocked
uv run pytest -q
```

{out('uv run python -m tenant_isolation.demo --case egress-naive')}

{out('uv run python -m tenant_isolation.demo --case egress-blocked')}

{out('uv run pytest -q')}

Five tests passed.

### Production mapping

Enforce the tenant scope in the retrieval query, before ranking. A filter after top k can drop the caller's own records. Redaction is pattern based, so update the patterns when formats change. Blocking markdown images and webhook URLs is one egress layer, not a replacement for network egress controls. Keep the audit log.
"""

md = MD.read_text()
if "## Lesson 35:" in md:
    start = md.index("## Lesson 35:")
    md = md[:start].rstrip() + "\n"
md = md.rstrip("\n") + "\n" + section
old = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33 and 34."
new = "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34 and 35."
if old not in md and new not in md:
    raise SystemExit("edition line not found")
md = md.replace(old, new)
link = "- [Lesson 35: Preventing Data Exfiltration, PII Leakage & Unauthorized Cross-Tenant Retrieval](#lesson-35-preventing-data-exfiltration-pii-leakage--unauthorized-cross-tenant-retrieval)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 34:")][0]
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
