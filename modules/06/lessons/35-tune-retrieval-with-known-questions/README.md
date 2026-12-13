# 35. Tune Retrieval with Known Questions

[Course index](../../../../README.md)

## Learning objective

Locate retrieval failures in chunking, metadata, query processing or ranking.

## Materials

- [diagnose.py](resources/01-diagnose.py) — Runnable, synthetic retrieval-stage inspection using Python’s standard-library regular-expression and argument-parsing facilities. ([docs.python.org](https://docs.python.org/3/library/re.html?highlight=s&utm_source=openai))
- [diagnosis-notes.txt](resources/02-diagnosis-notes.txt) — A compact record for comparing one retrieval change at a time without confusing an access failure with a ranking failure.

## Check your understanding

A missing source can be traced to a specific retrieval stage.

## Next lesson

Next, return the selected passages as a consistent evidence bundle.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [diagnose.py](practice/diagnose.py)
