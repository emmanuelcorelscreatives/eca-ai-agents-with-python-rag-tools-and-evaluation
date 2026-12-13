# 82. Release with Health Checks and a Smoke Test

[Course index](../../../../README.md)

## Learning objective

Verify retrieval, model access and draft approval in restricted staging using synthetic records.

## Materials

- [smoke_staging.py](resources/01-smoke_staging.py) — Runnable example smoke client for a restricted staging service implementing the route and response contract in the script. It performs no ticket submission.
- [staging-release-check.txt](resources/02-staging-release-check.txt) — Preparation, example response contract, and a concise release record for the smoke test.

## Check your understanding

A candidate release has been checked through its essential paths.

## Next lesson

Next, prepare for version changes and rollback.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [smoke_staging.py](practice/smoke_staging.py)
