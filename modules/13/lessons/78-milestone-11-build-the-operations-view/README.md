# 78. Milestone 11: Build the Operations View

[Course index](../../../../README.md)

## Learning objective

Summarize answer states, denials, errors, latency and estimated cost for a sample workload.

## Materials

- [sample_traces.jsonl](resources/01-sample_traces.jsonl.txt) — Eight synthetic, content-free request summaries for the demonstration. Structured outcome records and the exclusion of raw retrieval content follow operational logging guidance. ([cheatsheetseries.owasp.org](https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html))
- [ops_report.py](resources/02-ops_report.py) — Runnable standard-library report using JSON parsing, median, and decimal arithmetic. ([docs.python.org](https://docs.python.org/3/library/json.html))

## Check your understanding

You can inspect behavior and expense without exposing source content.

## Next lesson

Next, package the assistant for a restricted pilot.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [ops_report.py](practice/ops_report.py)
