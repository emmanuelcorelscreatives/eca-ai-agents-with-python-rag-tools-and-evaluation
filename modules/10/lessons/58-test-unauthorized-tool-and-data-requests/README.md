# 58. Test Unauthorized Tool and Data Requests

[Course index](../../../../README.md)

## Learning objective

Verify server-side rejection of cross-user retrieval and unapproved ticket actions.

## Materials

- [helpdesk.py](resources/01-helpdesk.py) — In-memory application boundary for the synthetic authorization exercise; its ticket sink cannot submit a real ticket.
- [tests/test_unauthorized_requests.py](resources/02-tests-test_unauthorized_requests.py) — Runnable synthetic tests for permitted retrieval, cross-user reads, and denied ticket actions; run from the project root with python -m pytest -q tests/test_unauthorized_requests.py.

## Check your understanding

Critical permissions hold independently of model compliance.

## Next lesson

Next, connect these checks into a layered defense.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [helpdesk.py](practice/helpdesk.py)
- [test_unauthorized_requests.py](practice/tests/test_unauthorized_requests.py)
