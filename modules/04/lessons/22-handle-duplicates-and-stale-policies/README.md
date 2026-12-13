# 22. Handle Duplicates and Stale Policies

[Course index](../../../../README.md)

## Learning objective

Use hashes and version metadata to flag repeated and superseded documents.

## Materials

- [dedupe_demo.py](resources/01-dedupe_demo.py) — Self-contained Python demonstration that creates synthetic policy files, flags exact copies and supported supersession, retains unresolved versions, and writes a traceable JSON manifest.

## Check your understanding

The corpus can expose repeated or outdated guidance without losing its history.

## Next lesson

Next, assign access rules to those sources.

- [Extracted dedupe_demo.py](practice/dedupe_demo.py) — source-only copy; read the original resource for setup and checks.

### Check the corpus manifest

Copy `dedupe_demo.py` into a fresh practice directory before running it: the script writes its synthetic corpus and `corpus_manifest.json` beside itself. With `python dedupe_demo.py`, expect `leave-2025` to be superseded, `leave-2026` to be the current candidate, and `leave-copy` to point to `leave-2026` as a duplicate. Repeat in a second fresh directory with `python dedupe_demo.py --unlinked`: the unlinked edition and `leave-2026` need review. A newer date alone does not establish which policy is authoritative.
