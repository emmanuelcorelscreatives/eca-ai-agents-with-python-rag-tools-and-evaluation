# 89. Demonstrate Monitoring and Failure Handling

[Course index](../../../../README.md)

## Learning objective

Show sanitized traces, budget and timeout outcomes, reapproval after edits and a safe restart.

## Materials

- [operations_replay.py](resources/01-operations_replay.py) — Runnable standard-library fixture for inspecting sanitized events, a budget stop, a real local subprocess timeout, saved draft versions, and restart eligibility. Python documents the timeout and file-replacement operations; OWASP recommends excluding sensitive request content from routine retrieval traces. ([docs.python.org](https://docs.python.org/3/library/subprocess.html?highlight=universal_newlines&utm_source=openai))
- [Pilot operator replay](resources/02-Pilot-operator-replay.txt) — Run each command as a separate process, in order, from the directory containing the supplied Python file. On Windows, `py` can be used in place of `python` when that is the configured launcher. ([docs.python.org](https://docs.python.org/3/using/windows.html?highlight=pylauncher&utm_source=openai))

## Check your understanding

The project exposes failures and recovers without quietly crossing a control boundary.

## Next lesson

Next, present the application and hand its evidence to a reviewer.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [operations_replay.py](practice/operations_replay.py)
