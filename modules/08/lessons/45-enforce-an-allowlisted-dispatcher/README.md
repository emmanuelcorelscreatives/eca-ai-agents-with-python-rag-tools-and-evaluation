# 45. Enforce an Allowlisted Dispatcher

[Course index](../../../../README.md)

## Learning objective

Reject unknown tools, invalid operations and arbitrary commands or destinations.

## Materials

- [dispatcher.py](resources/01-dispatcher.py) — Complete, runnable example of an explicit help-desk tool dispatcher.
- [test_dispatcher.py](resources/02-test_dispatcher.py) — Executable allowed-route and rejection checks using recording substitutes.
- [Implementation references](resources/03-Implementation-references.txt) — Primary references for the Python mechanisms and allowlist approach used in the exercise.

## Check your understanding

Only named, implemented operations can reach execution.

## Next lesson

Next, enforce permissions for each allowed operation.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [test_dispatcher.py](practice/test_dispatcher.py)
- [dispatcher.py](practice/dispatcher.py)
