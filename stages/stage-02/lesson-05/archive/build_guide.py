#!/usr/bin/env python3
"""Append Lesson 5 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import subprocess
from pathlib import Path
import markdown

REPO = Path("/workspace/ai-agents-2027/repo")
L5 = REPO / "stages/stage-02/lesson-05"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"
BUILD = Path("/workspace/ai-agents-2027/lesson05")

def block(rel, lang, start=None, end=None):
    lines = (L5 / rel).read_text().rstrip("\n").split("\n")
    numbered = [f"{i:>3}  {l}" for i, l in enumerate(lines, 1)]
    if start is not None:
        numbered = numbered[start - 1:end]
    return f"```{lang}\n" + "\n".join(numbered) + "\n```"

def out(cmd):
    res = subprocess.run(cmd, shell=True, cwd=L5, text=True, capture_output=True)
    return "```text\n" + (res.stdout + res.stderr).rstrip() + "\n```"

section = f"""
## Lesson 5: Provider-Agnostic Model Clients, Timeouts, Bounded Retries & Version Pinning

Folder: `stages/stage-02/lesson-05/`

Stage 1 mapped the trust boundaries. This lesson builds the client the help-desk agent uses to talk to a model. A model call is a network call: it can hang, fail for a moment, or quietly answer with a different model version. The client gives the agent one interface over a mock, local Ollama and an OpenAI-compatible cloud API, and enforces timeouts, bounded retries and a pinned model version in one place.

### Commands

```bash
cd stages/stage-02/lesson-05
uv sync --locked
uv run python naive/naive_client.py --scenario slow
uv run python naive/naive_client.py --scenario down
uv run python naive/naive_client.py --scenario latest
uv run python -m helpdesk_clients.demo --show-pins
uv run python -m helpdesk_clients.demo --provider ollama --model latest
uv run python -m helpdesk_clients.demo --provider ollama --model helpdesk-mini:2027-06
uv run python -m helpdesk_clients.demo --compare
uv run python -m helpdesk_clients.demo --provider ollama --scenario flaky
uv run python -m helpdesk_clients.demo --provider ollama --scenario ratelimit
uv run python -m helpdesk_clients.demo --provider ollama --scenario always503
uv run python -m helpdesk_clients.demo --provider ollama --scenario slow --read-timeout 1
uv run python -m helpdesk_clients.demo --provider openai_compatible --scenario auth
uv run python -m helpdesk_clients.demo --provider ollama --scenario latest
uv run python -m pytest -v
```

The demo starts the local stub server (`src/helpdesk_clients/stub_server.py`) for `ollama` and `openai_compatible`, so every command runs offline with no API key. Pass `--base-url` to call a real server.

### Failure first: no timeout, endless retries, no pin (`naive/naive_client.py`)

{block('naive/naive_client.py', 'python')}

- Line 24, `naive_call`: `timeout=None` means no timeout at all. If the server accepts the connection and never answers, this line waits forever.
- Line 29, `while True`: the retry loop has no maximum number of attempts and no pause between attempts, so a failing server is retried instantly and forever. The `safety_cap` exists only so the demo can end.
- Line 44: the `latest` scenario asks for the model `latest`, a moving tag that points at whatever model the server currently calls newest.

{out('uv run python naive/naive_client.py --scenario slow')}

{out('uv run python naive/naive_client.py --scenario down')}

{out('uv run python naive/naive_client.py --scenario latest')}

The slow run waits the full 3.0s because no timeout was set. The down run retries immediately six times until the demo safety cap stops it. The latest run requested `latest`, and the server answered as `helpdesk-mini:2027-06`; nothing in the naive code noticed.

### Pinned versions (`model_pins.json`)

{block('model_pins.json', 'json')}

### Settings and pin checks (`src/helpdesk_clients/config.py`)

{block('src/helpdesk_clients/config.py', 'python', 32, 57)}

- Lines 36-37: connect and read timeouts are separate, because connecting to a dead server and waiting for a slow answer are different problems.
- Line 38: `max_attempts` defaults to 3 and cannot exceed 5, so a typo cannot create a hundred retries.
- Lines 39-41: backoff starts at 0.5s, never exceeds 4s, and the whole call has a 20s budget.
- Line 42: the API key is a `SecretStr`, so it is hidden when printed.
- Lines 47-48: `latest`, `default` and any tag ending in `:latest` are rejected as moving tags.
- Lines 49-52: a model that is not the pinned model for the provider is rejected before any request is sent.

{out('uv run python -m helpdesk_clients.demo --provider ollama --model latest')}

{out('uv run python -m helpdesk_clients.demo --provider ollama --model helpdesk-mini:2027-06')}

### The same question through three providers

{out('uv run python -m helpdesk_clients.demo --compare')}

Three providers, one output shape: `RESULT`, `answered by` and `answer`. The cloud key shows `set (hidden)`.

### Client: reply, errors, timeouts, retries and version check (`src/helpdesk_clients/client.py`)

{block('src/helpdesk_clients/client.py', 'python')}

- Line 18: `RETRYABLE_STATUS` lists 429, 500, 502, 503 and 504. These can succeed later, so they are worth retrying.
- Lines 21-27: `ModelReply` is the one reply shape: provider, model, text, attempts and elapsed seconds.
- Lines 34-51: `TransientError` is temporary and may carry `retry_after_s`. `PermanentError` cannot be fixed by retrying. `RetryBudgetExceeded` means the attempts or the time budget ran out. `ModelVersionMismatch` means the server answered with a different model.
- Lines 54-55: `ModelClient` is a Protocol with one method, `complete`. Any object with that method is a client.
- Lines 58-66: `backoff_delay` grows exponentially (0.5, 1, 2, 4 seconds) and is capped. A `Retry-After` value raises the delay, still capped.
- Line 78: the loop counts from 1 to `max_attempts`, a hard ceiling on tries.
- Lines 81-82: a `PermanentError` is re-raised immediately, with no retry.
- Lines 88-93: if the time spent plus the next delay would pass the total budget, the client stops with `RetryBudgetExceeded`.
- Lines 96-99: after success, the model the server reported is compared with the pinned model. A mismatch raises `ModelVersionMismatch`, and the answer is not returned.
- Lines 134-139: `httpx.Timeout` sets connect, read, write and pool timeouts separately.
- Lines 154-160: timeouts and connection errors become `TransientError`.
- Lines 161-168: retryable statuses become `TransientError`; any other 4xx or 5xx, such as 401, becomes `PermanentError`.
- Lines 184-186: `build_client` returns the mock or the HTTP client. The caller only uses `complete()`.

### Retries, timeouts and permanent errors in action

{out('uv run python -m helpdesk_clients.demo --provider ollama --scenario flaky')}

{out('uv run python -m helpdesk_clients.demo --provider ollama --scenario ratelimit')}

{out('uv run python -m helpdesk_clients.demo --provider ollama --scenario always503')}

{out('uv run python -m helpdesk_clients.demo --provider ollama --scenario slow --read-timeout 1')}

{out('uv run python -m helpdesk_clients.demo --provider openai_compatible --scenario auth')}

### Version pinning in action

{out('uv run python -m helpdesk_clients.demo --provider ollama --scenario latest')}

### Tests

{block('tests/test_clients.py', 'python')}

{out('uv run python -m pytest -v')}

### Naive vs. production

| Concern | Naive client | Production client |
|---|---|---|
| Waiting | `timeout=None`, waits forever | Separate connect and read timeouts |
| Retrying | `while True`, immediate retries | Only temporary errors, exponential backoff, attempt limit and time budget |
| Permanent errors | Retried like any other error | 401 and other non-retryable errors stop after one call |
| Model version | Asks for `latest` and accepts any answer | Pinned model per provider, and the answering model is checked |
| Providers | One hardcoded call | One interface over mock, Ollama and cloud |
"""

md = MD.read_text()
if "\n## Lesson 5: Provider-Agnostic Model Clients" in md:
    md = md[:md.index("\n## Lesson 5: Provider-Agnostic Model Clients")]
md = md.rstrip("\n") + "\n" + section
md = md.replace("**Covered in this edition:** Lessons 1, 2, 3 and 4.", "**Covered in this edition:** Lessons 1, 2, 3, 4 and 5.")
l5link = "- [Lesson 5: Provider-Agnostic Model Clients, Timeouts, Bounded Retries & Version Pinning](#lesson-5-provider-agnostic-model-clients-timeouts-bounded-retries--version-pinning)"
if l5link not in md:
    anchor4 = [l for l in md.split("\n") if l.startswith("- [Lesson 4:")][0]
    md = md.replace(anchor4, anchor4 + "\n" + l5link)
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
