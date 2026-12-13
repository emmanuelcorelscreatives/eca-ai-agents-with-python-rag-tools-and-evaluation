# 47. Bound Steps, Time and Token Use

[Course index](../../../../README.md)

## Learning objective

End the tool loop at configured iteration, time and request-budget limits.

## Materials

- [loop_budget.py](resources/01-loop_budget.py) — Runnable, standard-library-only simulation of per-request loop limits. Python documents the properties of the monotonic clock; stopping a wait does not by itself cancel work already running. ([docs.python.org](https://docs.python.org/3/library/time.html))
- [Run the simulated loop](resources/02-Run-the-simulated-loop.txt) — Run the supplied file with an available Python command. Python's Windows documentation supports both command forms. ([docs.python.org](https://docs.python.org/3/using/windows.html?utm_source=openai))

## Check your understanding

The loop cannot continue indefinitely or exceed its configured request budget.

## Next lesson

Next, challenge the complete controlled loop with valid and invalid calls.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [loop_budget.py](practice/loop_budget.py)
