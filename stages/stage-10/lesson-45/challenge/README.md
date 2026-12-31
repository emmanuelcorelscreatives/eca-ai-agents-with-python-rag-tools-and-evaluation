# Lesson 45 Challenge: Per-Workflow Strict Refusal Mode

Extend `pilot_router` so that:
1. `AskRequest` accepts an optional `allow_downgrade: bool = True` field.
2. When a frontier question does not fit in the remaining tenant budget and `allow_downgrade` is `False`, return HTTP `402` immediately instead of downgrading to `mini-2027`.
3. Add a `pytest` test in `tests/test_pilot_router.py` covering both `allow_downgrade=True` (downgrades to `mini-2027`) and `allow_downgrade=False` (returns `402`).
