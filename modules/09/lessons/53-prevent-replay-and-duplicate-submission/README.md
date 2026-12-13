# 53. Prevent Replay and Duplicate Submission

[Course index](../../../../README.md)

## Learning objective

Consume approval once and use an idempotency key for optional sandbox submission.

## Materials

- [replay_demo.py](resources/01-replay_demo.py) — Runnable standard-library demonstration of single-use approval, a durable outbox, a lost reply, and idempotent retry against a separate local mock sandbox. Run with python replay_demo.py in a fresh working directory.

## Check your understanding

A repeated request cannot reuse approval to create duplicate actions.

## Next lesson

Next, exercise the full review workflow.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [replay_demo.py](practice/replay_demo.py)
