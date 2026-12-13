# 69. Test the Approval State Machine

[Course index](../../../../README.md)

## Learning objective

Assert edit, reject, expiry, duplicate-request and unauthorized-reviewer outcomes.

## Materials

- [approval_state.py](resources/01-approval_state.py) — Small, isolated approval workflow used by the executable test example.
- [tests/test_approval_state.py](resources/02-tests-test_approval_state.py) — Runnable pytest assertions for edited, rejected, expired, repeated, and unauthorized approval decisions.

## Check your understanding

Approval rules are executable tests, not just workflow descriptions.

## Next lesson

Next, simulate failures in services outside the application.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [approval_state.py](practice/approval_state.py)
- [test_approval_state.py](practice/tests/test_approval_state.py)
