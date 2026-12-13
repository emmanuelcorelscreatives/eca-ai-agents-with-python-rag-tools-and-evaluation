# 31. Implement Semantic Retrieval

[Course index](../../../../README.md)

## Learning objective

Embed a question and inspect top-k candidates with source metadata.

## Materials

- [scripts/inspect_retrieval.py](resources/01-scripts-inspect_retrieval.py) — Run a local, synthetic-corpus-only Chroma search and inspect candidates with their stored provenance.
- [Semantic retrieval run sheet](resources/02-Semantic-retrieval-run-sheet.txt) — Supply repeatable example commands; replace the index values with the values recorded during indexing.
- [Candidate inspection checklist](resources/03-Candidate-inspection-checklist.txt) — Guide inspection of retrieved passages without treating a search hit as an answer or an authorization decision.

## Check your understanding

You can inspect what vector search finds for a question.

## Next lesson

Next, restrict those candidates to the requester’s authorized scope.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [inspect_retrieval.py](practice/scripts/inspect_retrieval.py)
