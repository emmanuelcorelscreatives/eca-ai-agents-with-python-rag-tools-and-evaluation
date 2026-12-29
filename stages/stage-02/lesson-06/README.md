# Stage 2, Lesson 6: Deterministic Mock Clients & Replay Fixtures for Fast, Zero-Cost pytest Runs

**Course:** AI Agents with Python 2027: RAG, Tools & Evaluation
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

Lesson 5 built one client interface with timeouts, bounded retries, and pinned model versions. This lesson makes the test double repeatable. A mock that mixes the clock into its answer can pass once and fail later, even when the agent code did not change.

You build:

- **`naive/flaky_mock.py`**: the failure-first mock that stamps the current time into every answer.
- **`fingerprint.py`**: a stable request key from the normalized prompt and the pinned model `mock-deterministic-2027`.
- **`replay.py`**: `record_fixture` writes one JSON fixture named by that key, and `ReplayClient.complete(prompt)` returns the recorded text with no network call.
- **Missing fixtures fail loudly**: `FixtureMiss` is raised instead of falling back to a live model.
- **`fixtures/`**: three recorded help-desk answers.
- **12 pytest checks** that run offline, including a check that replay never opens a socket.

## Run it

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

Every command runs offline. No API key is required.

Cheat sheet: [Lesson_06_Cheat_Sheet.pdf](Lesson_06_Cheat_Sheet.pdf).
