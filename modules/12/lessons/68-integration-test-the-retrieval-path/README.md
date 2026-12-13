# 68. Integration-Test the Retrieval Path

[Course index](../../../../README.md)

## Learning objective

Verify extraction, indexing and retrieval together against a versioned synthetic corpus.

## Materials

- [Versioned retrieval-path integration test](resources/01-Versioned-retrieval-path-integration-test.txt) — Adapt the three imports and their call signatures to the project's existing extraction, indexing, and retrieval entry points; keep those production functions under test. The example writes both fixture versions during the test and substitutes only a deterministic embedding provider.

## Check your understanding

The document-to-evidence path works across component boundaries.

## Next lesson

Next, test every important approval-state transition.

## Integrated offline practice

See the [runnable offline companion](../../../../offline_lab/README.md) for
secret-free integration checks, exact expected outcomes, exercises and limitations.
This supplement preserves the original downloads; it is not a live-model or
production-readiness claim.

## Versioned extraction practice

Use the [source-to-ingestion exercise](../../../../ingestion_lab/README.md)
for generated offline fixtures, provenance and failure classification. It
stops before indexing, so it does not replace the course integration route.
