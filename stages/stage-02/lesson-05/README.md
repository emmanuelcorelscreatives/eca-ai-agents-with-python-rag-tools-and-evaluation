# Stage 2, Lesson 5: Provider-Agnostic Model Clients, Timeouts, Bounded Retries & Version Pinning

**Course:** AI Agents with Python 2027: RAG, Tools & Evaluation
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

Stage 1 mapped the trust boundaries. This lesson builds the client the help-desk agent uses to talk to a model. A model call is a network call: it can hang, fail for a moment, or quietly answer with a different model version.

You build:

- **One client interface**: `complete(prompt) -> ModelReply`, implemented by a deterministic mock, local Ollama, and an OpenAI-compatible cloud API.
- **Timeouts**: separate connect and read timeouts, so a silent server cannot hold a request open forever.
- **Bounded retries**: only temporary failures (timeouts, connection errors, 429, 5xx) are retried, with exponential backoff, an attempt limit, and a total time budget. Permanent failures such as 401 are not retried.
- **Version pinning**: `model_pins.json` pins each provider's model. Moving tags such as `latest` are rejected, and an answer from a different model raises `ModelVersionMismatch`.
- **`naive/naive_client.py`**: the failure-first example with `timeout=None`, a `while True` retry loop, and the model `latest`.
- **`stub_server.py`**: a local offline stand-in for a model server that can be slow, flaky, rate limited, down, reject a key, or answer as a different model.
- **13 pytest checks** that run offline.

## Run it

```bash
cd stages/stage-02/lesson-05
uv sync --locked
uv run python naive/naive_client.py --scenario slow
uv run python naive/naive_client.py --scenario down
uv run python naive/naive_client.py --scenario latest
uv run python -m helpdesk_clients.demo --show-pins
uv run python -m helpdesk_clients.demo --provider ollama --model latest
uv run python -m helpdesk_clients.demo --compare
uv run python -m helpdesk_clients.demo --provider ollama --scenario flaky
uv run python -m helpdesk_clients.demo --provider ollama --scenario ratelimit
uv run python -m helpdesk_clients.demo --provider ollama --scenario always503
uv run python -m helpdesk_clients.demo --provider ollama --scenario slow --read-timeout 1
uv run python -m helpdesk_clients.demo --provider openai_compatible --scenario auth
uv run python -m helpdesk_clients.demo --provider ollama --scenario latest
uv run python -m pytest -v
```

The demo starts the local stub server for `ollama` and `openai_compatible`, so every command runs offline with no API key. To call a real server, pass `--base-url`.

Cheat sheet: [Lesson_05_Cheat_Sheet.pdf](Lesson_05_Cheat_Sheet.pdf).
