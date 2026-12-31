# Lesson 45 Challenge Solution Outline

1. In `src/pilot_router/schemas.py`, add `allow_downgrade: bool = True` to `AskRequest`.
2. In `src/pilot_router/app.py`, update the downgrade branch to check:
   `if req.allow_downgrade and tier == "frontier" and budget.fits(req.tenant_id, TIER_COST["small"]):`
3. In `tests/test_pilot_router.py`, send a hard request with remaining budget `$0.014` and `allow_downgrade=False` and assert `resp.status_code == 402` and `resp.json()["tier"] == "blocked"`.
