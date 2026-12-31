# Stage 10 mini-challenge

The typed service already rejects an empty question and streams the refund-window answer.

1. From `stages/stage-10/lesson-43`, run `uv run python -m pilot_api.demo --case invalid` and confirm the status is 422.
2. Add a question field rule, or a new route check, so a question made only of spaces is also rejected with status 422.
3. Run `uv run python -m pilot_api.demo --case stream` and confirm the six chunks still join to `no, the window is 30 days`.
4. Run `uv run pytest -q`. Keep the existing six tests passing, and add one test for the spaces-only question.

Keep the lab offline. Call the app through the FastAPI test client.
