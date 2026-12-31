#!/usr/bin/env python3
"""Append Lesson 45 to COMMANDS_AND_EXPLANATIONS.md and regenerate the course PDF."""
from pathlib import Path
import re, subprocess

REPO = Path("/workspace/ai-agents-2027/repo")
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"

text = MD.read_text(encoding="utf-8")
text = re.sub(r"\*\*Course Edition:\*\* Lessons 1 through \d+ \(2027\)", "**Course Edition:** Lessons 1 through 45 (2027)", text)

toc_line = "- [Lesson 45: Cost-Aware Model Routing (Small vs. Frontier Models) & Budget Alerts](#lesson-45-cost-aware-model-routing-small-vs-frontier-models--budget-alerts)"
if toc_line not in text:
    text = re.sub(r"(- \[Lesson 44:[^\n]+\]\([^\n]+\))", r"\1\n" + toc_line, text, count=1)

section = """
---

## Lesson 45: Cost-Aware Model Routing (Small vs. Frontier Models) & Budget Alerts

**Folder:** `stages/stage-10/lesson-45`  
**Package:** `pilot_router`

### What This Lab Builds
A FastAPI pilot service that routes simple lookups to `mini-2027` (`$0.002`), reserves `frontier-2027` (`$0.030`) for long or complex dispute questions, tracks cumulative per-tenant spend with a `70%` warning alert and `100%` exceeded alert, downgrades frontier requests to `mini-2027` when only the small model fits, and returns HTTP `402` (`tier="blocked"`) once a tenant budget is exhausted.

### Commands to Run

```bash
cd stages/stage-10/lesson-45
uv sync
uv run python -m pilot_router.naive
uv run python -m pilot_router.demo --case route
uv run python -m pilot_router.demo --case alert
uv run python -m pilot_router.demo --case downgrade
uv run python -m pilot_router.demo --case block
uv run pytest -q
```

### Line-by-Line Walkthrough

1. **`src/pilot_router/pricing.py`**
   - Lines 5-6 define `SMALL_MODEL = "mini-2027"` and `FRONTIER_MODEL = "frontier-2027"`.
   - Lines 8-11 map `"small"` and `"frontier"` tiers to their model names in `TIER_MODEL`.
   - Lines 13-16 map `"small"` to `$0.002` and `"frontier"` to `$0.030` in `TIER_COST` so cost math stays explicit.

2. **`src/pilot_router/classifier.py`**
   - Line 5 lists `HARD_SIGNALS = ("dispute", "compare", "exception", "escalation", "damaged")`.
   - Lines 8-10 define `classify_tier(question)`, lowercase the input, collapse extra whitespace, and split into words.
   - Line 11 routes any question longer than 12 words to `"frontier"`.
   - Lines 13-14 return `"frontier"` if any hard signal appears in the normalized text; line 15 returns `"small"` otherwise.

3. **`src/pilot_router/budget.py`**
   - Lines 8-13 define the `BudgetAlert` dataclass (`tenant_id`, `level`, `spent_usd`, `limit_usd`).
   - Lines 16-21 define `BudgetTracker(limit_usd=0.050, warn_ratio=0.70)` with per-tenant `spent` and `alerts` stores.
   - Lines 23-27 define `current_spend()` and `fits(tenant_id, cost)` to check whether `current + cost <= limit_usd`.
   - Lines 29-41 define `record(tenant_id, cost)`: adds and rounds spend to 4 decimals, computes `spent / limit_usd`, marks `"exceeded"` at `>= 1.0`, `"warning"` at `>= warn_ratio`, or `"ok"`, and appends a `BudgetAlert` whenever the level is not `"ok"`.

4. **`src/pilot_router/app.py`**
   - Lines 35-40 (`POST /ask`) call `classify_tier(req.question)`, look up `TIER_COST[tier]`, and initialize `downgraded = False`.
   - Lines 41-59 check `budget.fits(req.tenant_id, cost)`. If it does not fit, lines 42-45 downgrade a `"frontier"` request to `"small"` (`$0.002`, `downgraded = True`) when `"small"` still fits; otherwise lines 48-59 return HTTP `402` with `tier="blocked"`, `model="none"`, `cost_usd=0.0`, and `alert="exceeded"` without calling any model.
   - Lines 61-74 run the selected model, call `budget.record(...)`, and return the typed `AskResponse`.

5. **Expected Outputs & Tests (`tests/test_pilot_router.py`)**
   - `pilot_router.naive`: all 4 requests hit `frontier-2027` -> `TOTAL SPEND: $0.120`, `ROUTER: none`, `BUDGET ALERTS: none`.
   - `demo --case route`: 3 easy lookups hit `mini-2027` and 1 dispute hits `frontier-2027` -> `ROUTED SPEND: $0.036`, `SAVED: $0.084 (70%)`.
   - `demo --case alert`: spend reaches `$0.036/$0.050` (72%) -> `ALERT: warning`, recorded on `GET /alerts`.
   - `demo --case downgrade`: 2nd hard request downgrades to `mini-2027` -> `$0.038/$0.050`, `DOWNGRADED: True`.
   - `demo --case block`: `$0.030` budget exhausted by 1st hard request -> next easy request returns `STATUS: 402 MODEL: none TIER: blocked`.
   - `uv run pytest -q`: **6 passed** (easy routing, hard routing, 70% savings, warning alert at 70%, downgrade when only small fits, and 402 block when exhausted).
"""

if "## Lesson 45:" not in text:
    text = text.rstrip() + "\n" + section.lstrip()
else:
    text = re.sub(r"\n---\n\n## Lesson 45:.*\Z", "\n" + section.lstrip(), text, flags=re.S)

MD.write_text(text, encoding="utf-8")
print("Updated", MD, "bytes:", len(text))

import markdown
html_body = markdown.markdown(text, extensions=["fenced_code", "tables", "toc"])
html_doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: letter; margin: 0.6in; }}
body {{ font-family: "DejaVu Sans", Arial, sans-serif; font-size: 10pt; line-height: 1.45; color: #0f172a; }}
h1 {{ color: #0f2937; border-bottom: 2px solid #0ea5e9; padding-bottom: 6px; }}
h2 {{ color: #0f2937; margin-top: 20px; border-bottom: 1px solid #cbd5e1; padding-bottom: 4px; page-break-after: avoid; }}
h3 {{ color: #0369a1; margin-top: 12px; page-break-after: avoid; }}
code {{ font-family: "DejaVu Sans Mono", monospace; font-size: 8.8pt; background: #f1f5f9; padding: 1px 4px; border-radius: 3px; }}
pre {{ background: #f1f5f9; padding: 10px 12px; border-radius: 6px; overflow-x: auto; font-size: 8.5pt; border: 1px solid #cbd5e1; }}
pre code {{ background: none; padding: 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 9pt; }}
th, td {{ border: 1px solid #cbd5e1; padding: 5px 8px; text-align: left; }}
th {{ background: #e0f2fe; }}
</style></head><body>{html_body}</body></html>"""
tmp_html = Path("/workspace/ai-agents-2027/lesson45/guide_render.html")
tmp_html.write_text(html_doc, encoding="utf-8")
subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox", "--print-to-pdf-no-header", f"--print-to-pdf={PDF}", f"file://{tmp_html}"], check=True, stderr=subprocess.DEVNULL)
print("Generated", PDF, "bytes:", PDF.stat().st_size)
