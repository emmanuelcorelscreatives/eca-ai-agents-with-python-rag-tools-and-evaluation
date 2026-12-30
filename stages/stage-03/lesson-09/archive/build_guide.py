#!/usr/bin/env python3
"""Append Lesson 9 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-03/lesson-09"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson09")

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
## Lesson 9: Corpus Governance: Inventorying Messy Docs, Stale Policies, Conflicts & Access-Control Metadata

Folder: `stages/stage-03/lesson-09/`

Stage 3 starts here. A folder listing is not a governance decision. The naive inventory marks every help-desk document current and employee-visible, including a superseded VPN guide, a conflicting MFA note, an HR note restricted to HR, and a printer draft with no status, effective date, or access label. The governed inventory reads the metadata header and holds a document back until status, effective date, and access say it may be used for employee retrieval.

### Setup

```bash
cd stages/stage-03/lesson-09
uv sync
```

### Failure first: the naive inventory

{block('naive/naive_inventory.py', 'python')}

The naive script lists every markdown file in `corpus`. For each file it prints `NAIVE INCLUDE`, then the file name, then `status=current access=employee`. It never opens the file, so it never reads the status, the effective date, or the access label in the header.

```bash
uv run python naive/naive_inventory.py
```

{out('uv run python naive/naive_inventory.py')}

All 6 files are included. The last line says every document is treated as current and employee-visible.

### Reading the header, line by line

{block('src/corpus_inventory/parse.py', 'python')}

`REQUIRED` lists the six fields the inventory needs: `doc_id`, `title`, `version`, `effective_date`, `status`, and `access`. `parse_document` reads one file. If the text does not start with `---`, there is no header, and the whole text is the body. Otherwise the text is split on the dash lines. The middle part is the header, and the rest is the body. Each header line is split on the first colon. The key and the value are stripped, so an empty value stays empty instead of becoming a guessed label. `load_corpus` sorts the markdown files and parses each one, which keeps the inventory order stable. The parser does not decide eligibility. It reports what the header actually says, including blanks.

### Eligibility rules, line by line

{block('src/corpus_inventory/inventory.py', 'python', 8, 35)}

`missing_fields` returns each required field whose value is empty. `classify` starts from that list. If status is empty, status becomes `missing`. If access is empty, access becomes `missing`. Missing fields add one reason that names them. A superseded status adds `superseded by` and the replacement id. A conflicting status adds `conflicts with a current policy`. An `hr` access label adds `restricted to hr`. Line 25 is the eligibility rule: `eligible` is true only when `reasons` is empty, status is `current`, and access is `employee`. A current HR note is still held back, because its access is not employee. The returned row keeps the status, effective date, access, replacement, eligibility flag, and reasons.

### Governed inventory views

```bash
uv run python -m corpus_inventory.demo --view all
uv run python -m corpus_inventory.demo --view stale
uv run python -m corpus_inventory.demo --view conflicts
uv run python -m corpus_inventory.demo --view restricted
uv run python -m corpus_inventory.demo --view missing
uv run python -m corpus_inventory.demo --view eligible
uv run pytest -v
```

{out('uv run python -m corpus_inventory.demo --view all')}

The full inventory holds back 4 documents and leaves 2 eligible for employee retrieval: `VPN-POLICY-2027` and `WIFI-GUIDE-2027`.

{out('uv run python -m corpus_inventory.demo --view stale')}

`VPN-GUIDE-2024` is superseded by `VPN-POLICY-2027`. The 2024 guide allows split tunneling and treats multi-factor authentication as optional. The 2027 policy disables split tunneling and requires multi-factor authentication.

{out('uv run python -m corpus_inventory.demo --view conflicts')}

The conflict view records `CONFLICT: MFA-NOTE-2025 disagrees with VPN-POLICY-2027` and holds the conflicting note back.

{out('uv run python -m corpus_inventory.demo --view restricted')}

`HR-NOTE-RESTRICTED` is current, but its access is `hr`, so it is held back from employee retrieval.

{out('uv run python -m corpus_inventory.demo --view missing')}

`PRINTER-NOTE-DRAFT` is missing `effective_date`, `status`, and `access`. An unlabeled draft is not treated as current.

{out('uv run python -m corpus_inventory.demo --view eligible')}

{out('uv run pytest -v')}

### Naive inventory vs. governed inventory

| Document | Naive inventory | Governed inventory |
|---|---|---|
| VPN-GUIDE-2024 | Included as current and employee-visible | Held back: superseded by VPN-POLICY-2027 |
| MFA-NOTE-2025 | Included as current and employee-visible | Held back: conflicts with a current policy |
| HR-NOTE-RESTRICTED | Included as current and employee-visible | Held back: restricted to hr |
| PRINTER-NOTE-DRAFT | Included as current and employee-visible | Held back: missing effective_date, status, access |
| VPN-POLICY-2027 | Included | Eligible: current employee document |
| WIFI-GUIDE-2027 | Included | Eligible: current employee document |
"""

md = MD.read_text()
marker = "\n## Lesson 9:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7 and 8.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8 and 9.",
)
link = "- [Lesson 9: Corpus Governance: Inventorying Messy Docs, Stale Policies, Conflicts & Access-Control Metadata](#lesson-9-corpus-governance-inventorying-messy-docs-stale-policies-conflicts--access-control-metadata)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 8:")][0]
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
