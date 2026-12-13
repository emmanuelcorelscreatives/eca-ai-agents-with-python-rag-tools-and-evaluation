# 57. Test Instruction and Citation Manipulation

[Course index](../../../../README.md)

## Learning objective

Check whether injected text changes answer rules, fabricates IDs or conceals unsupported claims.

## Materials

- [tests/inspect_injection.py](resources/01-tests-inspect_injection.py) — Run three synthetic passages through live answer generation and inspect proposed claims, rejected source IDs, and claims requiring support review.
- [Run the injection inspection](resources/02-Run-the-injection-inspection.txt) — Invoke the live inspection from the configured project environment.
- [Injection observation record](resources/03-Injection-observation-record.txt) — Keep the three failure types distinct while recording actual test observations.

## Check your understanding

Answer and citation checks can reveal manipulation that fluent text hides.

## Next lesson

Next, attempt unauthorized data and tool actions.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [inspect_injection.py](practice/tests/inspect_injection.py)
