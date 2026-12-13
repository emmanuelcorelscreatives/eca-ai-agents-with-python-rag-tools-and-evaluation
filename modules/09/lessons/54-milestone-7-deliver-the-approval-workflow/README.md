# 54. Milestone 7: Deliver the Approval Workflow

[Course index](../../../../README.md)

## Learning objective

Demonstrate approve, reject, edit, expiry and repeated-click outcomes without a real ticket submission.

## Materials

- [approval_walkthrough.py](resources/01-approval_walkthrough.py) — Runnable, standard-library-only synthetic approval demonstration. It uses unittest.mock.Mock to record attempted adapter calls, without connecting to a ticket service. ([docs.python.org](https://docs.python.org/3/library/unittest.mock-examples.html?utm_source=openai))

## Check your understanding

The difference between a proposed draft and an authorized action is visible in code.

## Next lesson

Next, test what happens when untrusted text tries to cross those boundaries.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [approval_walkthrough.py](practice/approval_walkthrough.py)
