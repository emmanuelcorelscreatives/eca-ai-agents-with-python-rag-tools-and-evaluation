# Stage 9 mini-challenge solution

Add this case to `data/eval_cases.json`:

```json
{
  "id": "damaged-item",
  "question": "Can I get a refund for a damaged item?",
  "expected": "yes, a damaged item can be refunded"
}
```

Set the prompt-a answer to `yes, a damaged item can be refunded`.
Set the prompt-b answer to `no, damaged items cannot be refunded`.

Then run:

```bash
cd stages/stage-09/lesson-42
uv run python -m gate_lab.demo --case gate; echo EXIT:$?
```

The gate prints `REGRESSIONS: late-refund, damaged-item`, `CI GATE: FAIL`, and exit code 1.

If you added the case, update the score assertions in `tests/test_gate_lab.py` so the baseline is 5 of 5 and the candidate is 3 of 5, and include `damaged-item` in the regression list. Then `uv run pytest -q` passes.
