# Stage 1, Lesson 2: Modern Python AI Workspace Setup (uv, Python 3.13-3.15, pytest, Local Ollama & Provider-Agnostic Config)

**Course:** AI Agents with Python 2027: RAG, Tools & Evaluation
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

Lesson 1 compared three agent architectures. This lesson builds the workspace those architectures will run in, so the same code gives the same result on every machine and no secret ever ends up in source code.

You build a reproducible project with:

- **`pyproject.toml`**: project metadata, a supported Python range (`>=3.13,<3.16`), and dependency ranges for `httpx` and `pydantic`, with `pytest` in a dev group.
- **`.python-version`**: pins Python 3.13 for `uv`.
- **`uv.lock`**: exact versions of all 18 resolved packages, each with a sha256 fingerprint.
- **A provider-agnostic config switch**: `AGENT_PROVIDER` selects `mock`, `ollama`, or `openai_compatible`. Settings come from environment variables or a local `.env` file, are validated by Pydantic v2 (allowed providers, timeout bounds, URL scheme, key required for hosted providers), and the API key is stored as a `SecretStr` that is never printed.
- **One provider interface**: `MockProvider` (deterministic, offline) and `ChatCompletionsProvider` (any OpenAI-compatible `/chat/completions` server, including local Ollama at `http://127.0.0.1:11434/v1`), with timeouts and clear error messages.
- **20 pytest checks** that run offline, cost nothing, and use `httpx.MockTransport` instead of real servers.

## Files

| File | Purpose |
|---|---|
| `naive/naive_setup.py` | The failure-first example: hardcoded key, hardcoded provider, no timeout |
| `pyproject.toml` | Project definition, Python range, dependencies, pytest settings |
| `.python-version` | Pins Python 3.13 |
| `uv.lock` | Locked dependency versions and hashes |
| `.env.example` | Safe template for local configuration (no secrets) |
| `.gitignore` | Keeps `.venv/` and `.env` out of Git |
| `src/helpdesk_workspace/config.py` | Loads and validates provider configuration |
| `src/helpdesk_workspace/providers.py` | Mock and OpenAI-compatible providers behind one interface |
| `src/helpdesk_workspace/cli.py` | Command-line check of the active provider |
| `tests/conftest.py` | Clears `AGENT_*` variables before every test |
| `tests/test_config.py`, `tests/test_providers.py` | 20 offline tests |
| `Lesson_02_Cheat_Sheet.pdf` | One-page summary |

## Run it

```bash
cd stages/stage-01/lesson-02
uv --version
python3 --version
cat .python-version
uv python list --only-installed
uv run python naive/naive_setup.py
uv lock --check
uv sync --locked
uv tree
uv run python -m helpdesk_workspace.cli
uv run python -m helpdesk_workspace.cli --provider ollama
AGENT_PROVIDER=magic uv run python -m helpdesk_workspace.cli
AGENT_TIMEOUT_SECONDS=soon uv run python -m helpdesk_workspace.cli
AGENT_PROVIDER=openai_compatible uv run python -m helpdesk_workspace.cli
AGENT_PROVIDER=openai_compatible AGENT_API_KEY=sk-test-secret-value uv run python -m helpdesk_workspace.cli --show-config
AGENT_PROVIDER=ollama AGENT_BASE_URL=http://127.0.0.1:11999/v1 uv run python -m helpdesk_workspace.cli
ollama --version
ollama list
uv run python -m pytest -v
```

The `--provider ollama` run needs a local Ollama server (`ollama serve`) with the model pulled (`ollama pull qwen2.5:0.5b`). Every other command and all tests run offline with the mock provider. The test key `sk-test-secret-value` is a fake placeholder.

## Verified results

| Command | Result |
|---|---|
| `uv run python naive/naive_setup.py` | Prints `api_key=sk-demo-REPLACE-ME-not-a-real-key` in plain text |
| `uv run python -m helpdesk_workspace.cli` | `provider=mock ... base_url=(none, offline) timeout=30s api_key=not set` and the deterministic mock reply |
| `--provider ollama` | `provider=ollama ... base_url=http://127.0.0.1:11434/v1`, reply from local `qwen2.5:0.5b` |
| `AGENT_PROVIDER=magic` | `CONFIG ERROR: provider: Input should be 'mock', 'ollama' or 'openai_compatible'` (exit code 2) |
| `AGENT_TIMEOUT_SECONDS=soon` | `CONFIG ERROR: timeout_seconds: Input should be a valid number...` |
| `openai_compatible` without a key | `CONFIG ERROR: config: openai_compatible needs AGENT_API_KEY in the environment; never write it in code` |
| `openai_compatible` with a test key, `--show-config` | `api_key=set (hidden)` |
| Ollama address on a closed port | `PROVIDER ERROR: cannot connect to ollama at http://127.0.0.1:11999/v1; is the local server running?` |
| `uv run python -m pytest -v` | `20 passed` |

See the course guide: [Commands, Code & Line-by-Line Explanation Guide](../../../COMMANDS_AND_EXPLANATIONS.md).
