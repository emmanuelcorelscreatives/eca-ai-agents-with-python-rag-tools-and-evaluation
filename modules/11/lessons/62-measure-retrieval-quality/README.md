# 62. Measure Retrieval Quality

[Course index](../../../../README.md)

## Learning objective

Calculate recall at k against labeled supporting chunks for each authorized test identity.

## Materials

- [retrieval_eval.py](resources/01-retrieval_eval.py) — Runnable, synthetic recall-at-k example with per-identity averages and misses by question type.
- [Metric and evaluation references](resources/02-Metric-and-evaluation-references.txt) — Source grounding for recall, matching judgments to a collection, and reporting retrieval separately from answer quality.

## Check your understanding

Retrieval success has a concrete, separately reported measure.

## Next lesson

Next, score the answers produced from that evidence.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [retrieval_eval.py](practice/retrieval_eval.py)
