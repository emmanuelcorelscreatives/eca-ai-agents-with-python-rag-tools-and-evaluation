#!/usr/bin/env python3
"""Append Lesson 6 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
LAB = REPO / "stages/stage-02/lesson-06"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson06")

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
## Lesson 6: Deterministic Mock Clients & Replay Fixtures for Fast, Zero-Cost pytest Runs

Folder: `stages/stage-02/lesson-06/`

Lesson 5 built one client interface with timeouts, bounded retries and pinned versions. This lesson makes the test double repeatable. A mock that mixes the clock into its answer can pass once and fail later, even when the agent code did not change. Record an approved answer once, save it as a fixture named by a stable request key, and replay that exact text in every later test. Replay never opens a network connection. A missing fixture raises `FixtureMiss` instead of calling a live model.

### Commands

```bash
cd stages/stage-02/lesson-06
uv sync --locked
uv run python naive/flaky_mock.py
uv run python -m helpdesk_replay.demo --keys
uv run python -m helpdesk_replay.demo --record
uv run python -m helpdesk_replay.demo --show-fixture
uv run python -m helpdesk_replay.demo --replay
uv run python -m helpdesk_replay.demo --missing
uv run python -m pytest -v
```

### Failure first: naive/flaky_mock.py

{block('naive/flaky_mock.py', 'python')}

`flaky_answer` reads the clock and puts a millisecond stamp into the reply. The same prompt can return a different string on the next call, so a test cannot tell a real bug from a changing mock.

{out('uv run python naive/flaky_mock.py')}

### fingerprint.py, line by line

{block('src/helpdesk_replay/fingerprint.py', 'python')}

- `normalize_prompt` collapses whitespace, so extra spaces do not create a new key.
- `request_key` hashes JSON containing only the model and the normalized prompt. The clock and the process id are not inputs.
- The first 16 hex characters of the SHA-256 digest become the fixture file name.

{out('uv run python -m helpdesk_replay.demo --keys')}

### Record and inspect a fixture

{out('uv run python -m helpdesk_replay.demo --record')}

{out('uv run python -m helpdesk_replay.demo --show-fixture')}

The JSON stores the key, the pinned model, the provider, the normalized prompt and the approved text.

### replay.py, line by line

{block('src/helpdesk_replay/replay.py', 'python')}

- `PINNED_MODEL` is `mock-deterministic-2027`, the Lesson 5 mock pin.
- `record_fixture` writes one JSON file named by the request key.
- `ReplayClient.complete` increments the call count, builds the fixture path, and raises `FixtureMiss` if the file is missing.
- If the stored model or prompt does not match, it raises `FixtureMiss`.
- Only then does it return the recorded text, with source `fixture`. It never opens a network connection.

{out('uv run python -m helpdesk_replay.demo --replay')}

{out('uv run python -m helpdesk_replay.demo --missing')}

### pytest

{block('tests/test_replay.py', 'python')}

{out('uv run python -m pytest -v')}

### Naive vs. replay

| Concern | Flaky mock | Replay fixture |
|---|---|---|
| Same prompt twice | Clock stamp can change the answer | Recorded text is returned again |
| Lookup | None | Stable key from prompt and pinned model |
| Missing answer | Invents a new answer | Raises `FixtureMiss` |
| Network | Not required, but not repeatable | Never opened |
| Cost and speed | Unstable tests waste reruns | Local JSON, fast and zero cost |
"""

md = MD.read_text()
if "\n## Lesson 6: Deterministic Mock Clients" in md:
    md = md[:md.index("\n## Lesson 6: Deterministic Mock Clients")]
md = md.rstrip("\n") + "\n" + section
md = md.replace(
    "**Covered in this edition:** Lessons 1, 2, 3, 4 and 5.",
    "**Covered in this edition:** Lessons 1, 2, 3, 4, 5 and 6.",
)
link = "- [Lesson 6: Deterministic Mock Clients & Replay Fixtures for Fast, Zero-Cost pytest Runs](#lesson-6-deterministic-mock-clients--replay-fixtures-for-fast-zero-cost-pytest-runs)"
if link not in md:
    anchor = [l for l in md.split("\n") if l.startswith("- [Lesson 5:")][0]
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
