# 27. Create Document Embeddings

[Course index](../../../../README.md)

## Learning objective

Embed chunks in batches and report input-limit and embedding failures.

## Materials

- [embed_chunks.py](resources/01-embed_chunks.py) — Runnable synthetic-chunk example with token-aware request grouping, an offline simulated failure, optional live embedding, and per-chunk failure reporting.
- [Run the embedding example](resources/02-Run-the-embedding-example.txt) — Run the offline failure demonstration before optionally making a live embedding request.

## Check your understanding

Chunks now have vectors tied to a known embedding configuration.

## Next lesson

Next, store those vectors with the metadata search needs.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [embed_chunks.py](practice/embed_chunks.py)
