# Stage 10 mini-challenge solution

Reject a spaces-only question in the request model, before the agent runs.

In `src/pilot_api/schemas.py`, keep `question: str = Field(min_length=1)` and add a validator that strips the question and raises if nothing remains. FastAPI then returns status 422 for `"   "` the same way it rejects an empty question.

The stream route still yields each word plus a space, so the six chunks join to `no, the window is 30 days`.

Add a pytest that posts `{"question": "   "}` to `/ask` and asserts status 422. Run `uv run pytest -q` and keep the lab offline.
