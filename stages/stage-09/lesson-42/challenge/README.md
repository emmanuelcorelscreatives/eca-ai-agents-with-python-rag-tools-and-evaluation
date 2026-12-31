# Stage 9 mini-challenge

The CI gate already blocks prompt-b because the late-refund case regressed.

1. From `stages/stage-09/lesson-42`, run `uv run python -m gate_lab.demo --case gate` and confirm the exit code is 1.
2. Add one more recorded case to `data/eval_cases.json`: a question that asks whether a damaged item can be refunded. Give prompt-a the expected answer, and give prompt-b a wrong answer.
3. Run the gate again. It must still fail, and the regression list must include the new case.
4. Run `uv run pytest -q`. Update the baseline and candidate counts only if your new case changes them, and keep the lab offline.

Do not call a live model API.
