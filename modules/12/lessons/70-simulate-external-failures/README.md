# 70. Simulate External Failures

[Course index](../../../../README.md)

## Learning objective

Produce explicit recoverable outcomes for model timeouts, embedding errors and ticket-adapter failures.

## Materials

- [app/failures.py](resources/01-app-failures.py) — Runnable example of explicit outcomes at three external-call boundaries.
- [tests/test_external_failures.py](resources/02-tests-test_external_failures.py) — Reproducible mock tests for model, embedding, and ticket-adapter failures.
- [Run and inspect](resources/03-Run-and-inspect.txt) — Run the local failure tests and interpret the boundaries they exercise.

## Check your understanding

External failures leave the application in inspectable states.

## Next lesson

Next, run the right checks automatically on changes.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [failures.py](practice/app/failures.py)
- [test_external_failures.py](practice/tests/test_external_failures.py)
