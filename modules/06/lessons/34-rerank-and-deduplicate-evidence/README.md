# 34. Rerank and Deduplicate Evidence

[Course index](../../../../README.md)

## Learning objective

Select distinct, relevant authorized passages for a limited context window.

## Materials

- [evidence_selection.py](resources/01-evidence_selection.py) — Copy this self-contained demonstration into a Python file and run it with "python evidence_selection.py". It illustrates second-stage ordering and context selection; relevance scores are ranking signals, not truth probabilities. ([elastic.co](https://www.elastic.co/docs/solutions/search/ranking?utm_source=openai))

## Check your understanding

The context can favor useful, nonrepeated passages.

## Next lesson

Next, diagnose misses using known supporting chunks.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [evidence_selection.py](practice/evidence_selection.py)
