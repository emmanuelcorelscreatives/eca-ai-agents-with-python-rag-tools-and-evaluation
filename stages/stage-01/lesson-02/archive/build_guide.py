#!/usr/bin/env python3
"""Append Lesson 2 to COMMANDS_AND_EXPLANATIONS.md (idempotent) and rebuild the text-selectable PDF."""
import re, subprocess
from pathlib import Path

REPO = Path("/workspace/ai-agents-2027/repo")
L2 = REPO / "stages/stage-01/lesson-02"
MD = REPO / "COMMANDS_AND_EXPLANATIONS.md"
PDF = REPO / "AI_Agents_Python_2027_Commands_and_Explanations.pdf"

def block(rel, lang, start=None, end=None):
    lines = (L2 / rel).read_text().rstrip("\n").split("\n")
    if start is not None:
        lines = lines[start - 1:end]
    return f"```{lang}\n" + "\n".join(lines) + "\n```"

section = f"""
## Lesson 2: Modern Python AI Workspace Setup (uv, Python 3.13-3.15, pytest, Local Ollama & Provider-Agnostic Config)

Folder: `stages/stage-01/lesson-02/`

### Commands

```bash
cd stages/stage-01/lesson-02
uv --version
python3 --version
cat .python-version
uv python list --only-installed
nl -ba naive/naive_setup.py
uv run python naive/naive_setup.py
cat pyproject.toml
uv lock --check
head -20 uv.lock
uv sync --locked
uv tree
cat .env.example
cat .gitignore
nl -ba src/helpdesk_workspace/config.py
nl -ba src/helpdesk_workspace/providers.py
uv run python -m helpdesk_workspace.cli
uv run python -m helpdesk_workspace.cli --provider ollama
AGENT_PROVIDER=magic uv run python -m helpdesk_workspace.cli
AGENT_TIMEOUT_SECONDS=soon uv run python -m helpdesk_workspace.cli
AGENT_PROVIDER=openai_compatible uv run python -m helpdesk_workspace.cli
AGENT_PROVIDER=openai_compatible AGENT_API_KEY=sk-test-secret-value uv run python -m helpdesk_workspace.cli --show-config
AGENT_PROVIDER=ollama AGENT_BASE_URL=http://127.0.0.1:11999/v1 uv run python -m helpdesk_workspace.cli
ollama --version
ollama list
curl -s http://127.0.0.1:11434/api/tags
uv run python -m pytest -v
```

| Command | What it does |
|---|---|
| `uv --version` / `python3 --version` | Confirms uv 0.13.8 and Python 3.13.5 on the lab machine |
| `cat .python-version` | Shows `3.13`, the interpreter uv picks for this project |
| `uv python list --only-installed` | Lists interpreters uv can use |
| `uv run python naive/naive_setup.py` | Runs the failure-first example, which prints a fake key in plain text |
| `uv lock --check` | Confirms `uv.lock` matches `pyproject.toml` without changing anything |
| `uv sync --locked` | Installs exactly the locked versions; fails if the lock file is out of date |
| `uv tree` | Shows the dependency tree: 18 packages resolved |
| `uv run python -m helpdesk_workspace.cli` | Runs the provider check with the default `mock` provider |
| `--provider ollama` | Switches to local Ollama without editing code (needs `ollama serve` and `qwen2.5:0.5b`) |
| `AGENT_PROVIDER=magic ...` | Shows validation rejecting an unknown provider |
| `AGENT_TIMEOUT_SECONDS=soon ...` | Shows validation rejecting a non-numeric timeout |
| `AGENT_PROVIDER=openai_compatible ...` | Shows the missing-key guard |
| `... AGENT_API_KEY=sk-test-secret-value ... --show-config` | Shows `api_key=set (hidden)`; the fake test key is never printed |
| `AGENT_BASE_URL=http://127.0.0.1:11999/v1` | Points at a closed port to show the clear connection error |
| `uv run python -m pytest -v` | Runs the 20 offline tests; expect `20 passed` |

### Naive setup: the pattern that breaks (`naive/naive_setup.py`)

{block("naive/naive_setup.py", "python")}

**How it works, line by line**

- `API_KEY = "sk-demo-REPLACE-ME-not-a-real-key"` writes a secret into source code. The value here is a fake placeholder, but a real key written this way is copied into Git history, zip files, screenshots and logs. Deleting the line later does not remove it from history.
- `PROVIDER = "openai_compatible"` fixes the provider in code. Testing offline or moving to a local Ollama model means editing the source, and every edit can break something.
- `BASE_URL` and `MODEL` are fixed the same way, and nothing checks that they are valid.
- `describe()` builds one line that includes `API_KEY`, so running the file prints the key in plain text.
- There is no timeout anywhere, so a slow server could hang the program forever.

### Production project file (`pyproject.toml`)

{block("pyproject.toml", "toml")}

**How it works, line by line**

- `name`, `version` and `description` identify the project.
- `requires-python = ">=3.13,<3.16"` allows Python 3.13, 3.14 and 3.15 and refuses older or newer versions until they are tested.
- `"httpx>=0.28,<1"` allows safe httpx updates but blocks a future major version 1 that could break the code. `"pydantic>=2.10,<3"` does the same for Pydantic v2.
- `[dependency-groups] dev = ["pytest>=8.3,<10"]` keeps pytest, a developer tool, separate from runtime dependencies.
- `[build-system]` uses hatchling, and `packages = ["src/helpdesk_workspace"]` tells it where the package lives.
- `[tool.pytest.ini_options]` sets `testpaths = ["tests"]` and `addopts = "-ra"`, so pytest finds the tests folder and prints a short summary.

`.python-version` contains just `3.13`. `uv.lock` starts with `requires-python = ">=3.13, <3.16"`, and every `[[package]]` entry stores the exact version, download URL and `sha256` hash, so a tampered or corrupted download is rejected.

### Configuration template (`.env.example`) and `.gitignore`

{block(".env.example", "bash")}

{block(".gitignore", "text")}

- `AGENT_PROVIDER` is the switch: `mock`, `ollama` or `openai_compatible`.
- `AGENT_API_KEY=` is empty because `mock` and a local Ollama server need no key.
- Copy the template to `.env` and edit it locally. `.gitignore` lists `.venv/` and `.env`, so neither the installed environment nor real secrets are committed.

### Production config: `src/helpdesk_workspace/config.py`

{block("src/helpdesk_workspace/config.py", "python")}

**How it works, line by line**

- `ProviderName = Literal["mock", "ollama", "openai_compatible"]` lists the only allowed providers. Any other value, such as `magic`, is rejected by Pydantic.
- `DEFAULT_BASE_URLS` gives each provider its normal address, so users only set a URL when they need a different one.
- `ConfigError` is a dedicated error type, so callers can tell configuration mistakes apart from provider failures.
- `provider: ProviderName = "mock"` makes a fresh checkout run offline by default.
- `model: str = Field(default="qwen2.5:0.5b", min_length=1)` rejects an empty model name.
- `timeout_seconds: float = Field(default=30.0, gt=0, le=120)` rejects zero, negative, non-numeric and endless timeouts.
- `api_key: SecretStr | None = None` stores the key in a type whose printed form is `**********`.
- `fill_defaults_and_check_key` runs after field checks. It fills an empty `base_url`, rejects a URL without `http://` or `https://`, and refuses `openai_compatible` without a key, with a message saying the key belongs in `AGENT_API_KEY`.
- `secret_value()` returns the key only when a request needs it.
- `safe_summary()` prints `api_key=set (hidden)` or `api_key=not set`, never the key.
- `read_env_file()` reads simple `KEY=VALUE` lines from `.env` and skips blank lines and comments.
- `load_config()` merges sources in priority order: `.env` file, then real environment variables, then the `--provider` flag. On validation failure it turns Pydantic's error list into one short `CONFIG ERROR` message.

### Production providers: `src/helpdesk_workspace/providers.py`

{block("src/helpdesk_workspace/providers.py", "python")}

**How it works, line by line**

- `ProviderReply` carries the provider name, model and text, so every provider returns the same shape.
- `MockProvider.complete()` returns a fixed sentence plus the prompt word count. It never touches the network, costs nothing, and gives the same answer on every run.
- `ChatCompletionsProvider` calls any server that speaks the OpenAI-compatible `/chat/completions` API. Local Ollama serves it at `http://127.0.0.1:11434/v1`, so one client covers local and hosted providers.
- `transport` lets tests inject `httpx.MockTransport`, a fake server inside the test.
- The `Authorization: Bearer` header is added only when a key is set, so local Ollama receives no key.
- `httpx.Client(timeout=self.config.timeout_seconds, ...)` applies the validated timeout to the request.
- The three `except` blocks turn low-level errors into clear messages: a timeout, a refused connection ("is the local server running?"), and an HTTP error status.
- The response parser reads `choices[0].message.content` and raises a clear `ProviderError` if the shape is unexpected.
- `build_provider()` is the switch: `mock` returns `MockProvider`; `ollama` and `openai_compatible` return `ChatCompletionsProvider`.

### Command-line check: `src/helpdesk_workspace/cli.py`

{block("src/helpdesk_workspace/cli.py", "python")}

- `--provider` is limited to the three choices and overrides the environment.
- A `ConfigError` prints `CONFIG ERROR: ...` and exits with code 2.
- `ACTIVE CONFIG:` prints the safe summary, and `--show-config` stops there.
- A `ProviderError` prints `PROVIDER ERROR: ...` and exits with code 1.

### Tests: offline and zero-cost

{block("tests/conftest.py", "python")}

- The `clean_agent_env` fixture runs automatically before every test (`autouse=True`) and removes all five `AGENT_*` variables, so a developer's own environment cannot change test results.

{block("tests/test_config.py", "python")}

{block("tests/test_providers.py", "python")}

- Config tests cover the mock default, switching to Ollama, the command-line override, `.env` priority, and every rejection: unknown provider, bad timeouts, URL without a scheme, and `openai_compatible` without a key. One test asserts the secret appears neither in `repr(config)` nor in `safe_summary()`.
- Provider tests use `httpx.MockTransport` to check reply parsing, that the bearer header is sent only when a key exists, and that connection errors, timeouts and HTTP 401 become clear `ProviderError` messages.

### Real output, verified

```text
$ uv run python naive/naive_setup.py
NAIVE SETUP
provider=openai_compatible model=example-chat-model base_url=https://api.example-provider.com/v1 api_key=sk-demo-REPLACE-ME-not-a-real-key
Problems: the key is in the source, the provider is fixed, and no timeout is set.

$ uv run python -m helpdesk_workspace.cli
ACTIVE CONFIG: provider=mock model=qwen2.5:0.5b base_url=(none, offline) timeout=30s api_key=not set
QUESTION: How do I connect to the company VPN?
REPLY from mock (mock-deterministic): MOCK ANSWER: connect with the current 2027 VPN policy and keep MFA on. (prompt had 8 words)

$ uv run python -m helpdesk_workspace.cli --provider ollama
ACTIVE CONFIG: provider=ollama model=qwen2.5:0.5b base_url=http://127.0.0.1:11434/v1 timeout=30s api_key=not set
QUESTION: How do I connect to the company VPN?
REPLY from ollama (qwen2.5:0.5b): To connect to the company's VPN, ...

$ AGENT_PROVIDER=magic uv run python -m helpdesk_workspace.cli
CONFIG ERROR: provider: Input should be 'mock', 'ollama' or 'openai_compatible'

$ AGENT_TIMEOUT_SECONDS=soon uv run python -m helpdesk_workspace.cli
CONFIG ERROR: timeout_seconds: Input should be a valid number, unable to parse string as a number

$ AGENT_PROVIDER=openai_compatible uv run python -m helpdesk_workspace.cli
CONFIG ERROR: config: openai_compatible needs AGENT_API_KEY in the environment; never write it in code

$ AGENT_PROVIDER=openai_compatible AGENT_API_KEY=sk-test-secret-value uv run python -m helpdesk_workspace.cli --show-config
ACTIVE CONFIG: provider=openai_compatible model=qwen2.5:0.5b base_url=https://api.openai.com/v1 timeout=30s api_key=set (hidden)

$ AGENT_PROVIDER=ollama AGENT_BASE_URL=http://127.0.0.1:11999/v1 uv run python -m helpdesk_workspace.cli
ACTIVE CONFIG: provider=ollama model=qwen2.5:0.5b base_url=http://127.0.0.1:11999/v1 timeout=30s api_key=not set
PROVIDER ERROR: cannot connect to ollama at http://127.0.0.1:11999/v1; is the local server running?

$ uv run python -m pytest -q
20 passed in 0.17s
```

The local `qwen2.5:0.5b` reply is shortened above; the small model answers from its own training, not from the help-desk documents. Grounding answers in documents is added in the RAG lessons.

### Naive vs. production

| Concern | Naive setup | Production workspace |
|---|---|---|
| API key | Written in source and printed | Environment variable, `SecretStr`, shown as hidden |
| Provider | Fixed in code | `AGENT_PROVIDER` or `--provider` switch |
| Python version | Whatever is installed | `.python-version` and `requires-python` |
| Dependencies | Latest versions, drift over time | `uv.lock` with exact versions and hashes |
| Timeout | None | Validated, default 30 s, at most 120 s |
| Bad settings | Fail later, confusingly | `CONFIG ERROR` before any request |
| Tests | Call real services, cost money | 20 offline tests with a mock transport |
"""

text = MD.read_text()
marker = "## Lesson 2: Modern Python AI Workspace Setup"
if marker in text:
    text = text[:text.index(marker)].rstrip() + "\n"
text = text.replace("**Covered in this edition:** Lesson 1. Later lessons are appended as they are built.",
                    "**Covered in this edition:** Lessons 1 and 2. Later lessons are appended as they are built.")
toc_line = "- [Lesson 1: RAG vs. Workflows vs. Autonomous Agents (Choosing the Right Architecture)](#lesson-1-rag-vs-workflows-vs-autonomous-agents-choosing-the-right-architecture)"
toc2 = "- [Lesson 2: Modern Python AI Workspace Setup (uv, Python 3.13-3.15, pytest, Local Ollama & Provider-Agnostic Config)](#lesson-2-modern-python-ai-workspace-setup-uv-python-313-315-pytest-local-ollama--provider-agnostic-config)"
if toc2 not in text:
    text = text.replace(toc_line, toc_line + "\n" + toc2)
text = text.rstrip() + "\n" + section
MD.write_text(text)

import markdown
body = markdown.markdown(text, extensions=["fenced_code", "tables", "toc", "sane_lists"])
css = """
@page { size: A4; margin: 16mm 15mm; }
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111827; }
h1 { font-size: 24pt; color: #0b3b8c; margin-bottom: 4px; }
h2 { font-size: 16pt; color: #0b3b8c; border-bottom: 2px solid #0b3b8c; padding-bottom: 3px; margin-top: 26px; page-break-before: auto; }
h3 { font-size: 12.5pt; color: #0f4c81; margin-top: 18px; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; background: #f1f5f9; padding: 0 3px; border-radius: 3px; }
pre { background: #f6f8fb; border: 1px solid #d6dee8; border-radius: 6px; padding: 8px 10px; white-space: pre-wrap; word-break: break-word; page-break-inside: avoid; }
pre code { background: none; padding: 0; font-size: 8.6pt; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 9.3pt; }
th, td { border: 1px solid #cbd5e1; padding: 4px 6px; vertical-align: top; text-align: left; }
th { background: #e8eef7; }
"""
html = f"<!doctype html><html><head><meta charset='utf-8'><title>AI Agents with Python 2027: Commands, Code &amp; Line-by-Line Explanation Guide</title><style>{css}</style></head><body>{body}</body></html>"
hp = Path("/workspace/ai-agents-2027/lesson02/guide_render.html")
hp.write_text(html)
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={PDF}", hp.as_uri()], check=True, capture_output=True)
print("guide rebuilt", PDF)
