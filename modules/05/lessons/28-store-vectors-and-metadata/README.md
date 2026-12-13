# 28. Store Vectors and Metadata

[Course index](../../../../README.md)

## Learning objective

Build a local vector index that preserves chunk IDs, versions, locations and access scopes.

## Materials

- [index_input.json](resources/01-index_input.json) — Synthetic document and chunk records with illustrative vectors for the local-index demonstration.
- [index_demo.py](resources/02-index_demo.py) — One-time local Chroma build and separate-process inspection that checks stored metadata and traces a vector hit to source records.

## Check your understanding

A vector hit can lead back to its source and permissions.

## Next lesson

Next, keep the index correct as documents change.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [index_demo.py](practice/index_demo.py)
