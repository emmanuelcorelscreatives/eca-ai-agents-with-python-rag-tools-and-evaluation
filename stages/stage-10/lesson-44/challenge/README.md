# Stage 10 mini-challenge

The token bucket starts with capacity 2, so alpha's third request returns status 429.

1. From `stages/stage-10/lesson-44`, run `uv run python -m pilot_guard.demo --case rate` and confirm alpha request 3 returns status 429.
2. Change the bucket capacity from 2 to 3 in `src/pilot_guard/app.py`.
3. Run the rate case again. Alpha request 3 should now return status 200, and a fourth alpha request should return status 429.
4. Run `uv run pytest -q`. Update the rate-limit tests so they match the new capacity, and keep the lab offline.
