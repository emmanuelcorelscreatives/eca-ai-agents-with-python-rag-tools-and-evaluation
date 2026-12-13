# 83. Plan Rollback and Corpus Changes

[Course index](../../../../README.md)

## Learning objective

Version and test compatibility among application, prompt, model configuration and index snapshots.

## Materials

- [releases.json](resources/01-releases.json) — Synthetic, complete combinations for the compatibility exercise; these are not provider model identifiers.
- [release_gate.py](resources/02-release_gate.py) — Runnable, synthetic pre-promotion compatibility and current-permission checks. Run from the directory containing both supplied files with python release_gate.py.
- [retest-path.txt](resources/03-retest-path.txt) — A compact worksheet for selecting tests and recording the exact combination exercised in staging.

## Check your understanding

A change has a defined retest path and a compatible way back.

## Next lesson

Next, write down how people will operate the pilot.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [release_gate.py](practice/release_gate.py)
