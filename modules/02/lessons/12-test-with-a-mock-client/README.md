# 12. Test with a Mock Client

[Course index](../../../../README.md)

## Learning objective

Separate deterministic adapter unit tests from an explicitly invoked live-model smoke test.

## Materials

- [Mock client and live smoke test reference files](resources/01-Mock-client-and-live-smoke-test-reference-files.txt) — Provides the complete adapter seam, deterministic tests, live smoke test, and pytest discovery configuration used in the lesson.
- [Test execution commands](resources/02-Test-execution-commands.txt) — Runs collection inspection, the safe default unit suite, and the explicitly selected live smoke test.
- [Official implementation references](resources/03-Official-implementation-references.txt) — Records the official documentation supporting the SDK boundary, mock behavior, and pytest selection used in the example.

## Check your understanding

The API boundary is testable even when the live provider is unavailable.

## Next lesson

Next, define the application data the model may propose.
