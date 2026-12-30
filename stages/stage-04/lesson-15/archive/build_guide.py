#!/usr/bin/env python3
"""Append Lesson 15 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-04/lesson-15"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson15")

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
## Lesson 15: Pre-Retrieval Access Control (RBAC Metadata Filtering) & Freshness Boosts

Folder: `stages/stage-04/lesson-15/`

Lesson 14 fused BM25 and dense ranks. This lesson adds two controls around that hybrid retriever. The role filter is real metadata filtering: a chunk stays only when the caller role is listed in `allowed_roles`, and that check runs before BM25 and before the dense ranking. The freshness boost is a real exponential half-life applied after fusion. The dense side is still the Lesson 13 concept embedding, a simplified stand-in for a learned embedding model: replace `embed()` with a sentence-transformers encoder, or another embedding model, and keep cosine ranking, the pre-retrieval filter, and fusion.

### Setup

```bash
cd stages/stage-04/lesson-15
uv sync
```

### Metadata

{block('chunks/chunks.json', 'json', 23, 43)}

`vpn-breakglass` is allowed only for `admin`. `wifi-staff` was updated on `2027-01-02`. `wifi-staff-2025` was updated on `2025-03-01`.

### The role filter, line by line

{block('src/guard/access.py', 'python')}

`ROLES` lists `employee`, `contractor`, and `admin`. `allowed_for_role` rejects an unknown role, so a typo cannot mean allow everything. It then returns only chunks whose `allowed_roles` contain the caller role. `denied_for_role` returns the chunks that role cannot read. There is no scoring here. Permission is a metadata check, not a relevance score.

### Failure first: no filter, then a filter after ranking

```bash
uv run python -m guard.demo --view open --role contractor --query home
```

{out('uv run python -m guard.demo --view open --role contractor --query home')}

With no filter, `vpn-breakglass` ranks first at rrf `0.0328`, even though only `admin` may read it.

```bash
uv run python -m guard.demo --view post --role contractor --query home
```

{out('uv run python -m guard.demo --view post --role contractor --query home')}

The post view ranks the whole corpus, prints `vpn-breakglass` at rank 1, and only then drops it. The forbidden chunk was scored and shown before it was removed.

### Filter before ranking

```bash
uv run python -m guard.demo --view pre --role contractor --query home
uv run python -m guard.demo --view pre --role admin --query home
```

{out('uv run python -m guard.demo --view pre --role contractor --query home')}

For the contractor, eligible before ranking is 5. Removed before ranking: `vpn-breakglass`, `wifi-staff`, and `wifi-staff-2025`. `vpn-remote` ranks first at rrf `0.0164`.

{out('uv run python -m guard.demo --view pre --role admin --query home')}

For admin, removed before ranking is none, and `vpn-breakglass` ranks first because that role may read it.

### Freshness, line by line

{block('src/guard/freshness.py', 'python')}

`freshness = 0.5 ** (age_days / 180)`. `boosted = rrf * (1 + 1.0 * freshness)`. `AS_OF` is `2027-01-15`, so ages are repeatable. A future date is treated as age zero. The boost sorts by the boosted score, then by chunk id. It does not restore a chunk the role filter removed.

### Stale guide first, then the freshness boost

```bash
uv run python -m guard.demo --view fused --role employee --query wifi
uv run python -m guard.demo --view fresh --role employee --query wifi
```

{out('uv run python -m guard.demo --view fused --role employee --query wifi')}

Fusion ranks `wifi-staff-2025` first at rrf `0.0328`, because the older guide repeats office, Wi-Fi, and staff.

{out('uv run python -m guard.demo --view fresh --role employee --query wifi')}

After the boost, `wifi-staff` is first: age 13 days, freshness `0.9512`, boosted `0.0629`. `wifi-staff-2025` is second: age 685 days, freshness `0.0715`, boosted `0.0351`.

### A contractor cannot read the staff Wi-Fi guides

```bash
uv run python -m guard.demo --view pre --role contractor --query wifi
uv run pytest -v
```

{out('uv run python -m guard.demo --view pre --role contractor --query wifi')}

Both staff guides are removed before ranking, and no eligible chunk matches this query.

{out('uv run pytest -v')}

### Production mapping

Put the role filter in the retrieval query, before scoring: a Qdrant payload filter, a pgvector `WHERE` clause, or an Elasticsearch filter. Do not retrieve first and hide later. Take the role from the signed-in identity. The dense embedding remains the Lesson 13 stand-in.
"""

md = MD.read_text()
marker = "\n## Lesson 15:"
if marker in md:
    md = md[:md.index(marker)]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 and 14.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14 and 15.",
)
link = "- [Lesson 15: Pre-Retrieval Access Control (RBAC Metadata Filtering) & Freshness Boosts](#lesson-15-pre-retrieval-access-control-rbac-metadata-filtering--freshness-boosts)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 14:")][0]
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
