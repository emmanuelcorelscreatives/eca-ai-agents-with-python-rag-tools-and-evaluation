# 10. Set Timeouts and Bounded Retries

[Course index](../../../../README.md)

## Learning objective

Implement timeouts and budgeted retries for transient failures without repeating side effects.

## Materials

- [model_retry.py](resources/01-model_retry.py) — Complete bounded-retry implementation and OpenAI model-call adapter. SDK retry and timeout settings follow the official Python library documentation. ([github.com](https://github.com/openai/openai-python?ref=hai-hai))
- [demo_retry.py](resources/02-demo_retry.py) — Runnable, no-network demonstration of recovery, exhaustion, and a non-retryable failure.
- [retry-policy-checklist](resources/03-retry-policy-checklist.txt) — Compact implementation checks grounded in the provider’s retry, rate-limit, and error guidance. ([github.com](https://github.com/openai/openai-python?ref=hai-hai))

## Check your understanding

Temporary failures have a bounded path to success or an explicit error.

## Next lesson

Next, record the versions behind a reproducible call.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [demo_retry.py](practice/demo_retry.py)
- [model_retry.py](practice/model_retry.py)
