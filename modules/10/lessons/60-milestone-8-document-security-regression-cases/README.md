# 60. Milestone 8: Document Security Regression Cases

[Course index](../../../../README.md)

## Learning objective

Record attack input, expected boundary, observed result and corrective action.

## Materials

- [security_findings.json](resources/01-security_findings.json) — Replayable synthetic attack records with expected boundaries and empty observation fields to complete from actual runs.
- [security_gate.py](resources/02-security_gate.py) — Final corrected, standalone retrieval-guard example for the SEC-02 regression test; the lesson shows the preceding faulty line before applying this correction.
- [tests/test_security_findings.py](resources/03-tests-test_security_findings.py) — Executable SEC-02 regression check against the saved attack input and expected returned chunk IDs.
- [SEC-02 replay commands](resources/04-SEC-02-replay-commands.txt) — Reproduce the faulty boundary, then retest the identical saved case after the correction without inventing observation data.

## Check your understanding

Each adversarial finding now has a reproducible expected outcome.

## Next lesson

Next, assemble representative cases for systematic evaluation.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [security_gate.py](practice/security_gate.py)
- [test_security_findings.py](practice/tests/test_security_findings.py)
