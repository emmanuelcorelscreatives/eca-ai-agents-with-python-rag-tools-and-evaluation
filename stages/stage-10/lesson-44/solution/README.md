# Stage 10 mini-challenge solution

In `src/pilot_guard/app.py`, change both `TenantLimiter(capacity=2, ...)` calls to `capacity=3`, including the one inside `reset()`.

With capacity 3, alpha requests 1, 2, and 3 return status 200. The fourth alpha request returns status 429.

Update `test_third_alpha_request_is_rate_limited` and `test_other_tenant_keeps_its_own_bucket` so they spend three alpha tokens before expecting status 429. Then `uv run pytest -q` passes.
