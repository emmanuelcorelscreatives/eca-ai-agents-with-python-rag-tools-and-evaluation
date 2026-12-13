# 71. Run Regression Checks Automatically

[Course index](../../../../README.md)

## Learning objective

Configure secret-free CI tests and a separately invoked, budgeted live evaluation.

## Materials

- [Secret-free routine workflow](resources/01-Secret-free-routine-workflow.txt) — Example pull-request and main-branch workflow. The project’s pinned development dependency group must include pytest.
- [Separately triggered live workflow](resources/02-Separately-triggered-live-workflow.txt) — Example manual and scheduled workflow for an existing live evaluation suite; its environment and test runner must enforce the stated protections.
- [Regression-run checks](resources/03-Regression-run-checks.txt) — Confirm the workflows enforce the intended separation before relying on their results.

## Check your understanding

Routine checks can run reliably without consuming live API access.

## Next lesson

Next, turn one observed defect into a permanent regression test.
