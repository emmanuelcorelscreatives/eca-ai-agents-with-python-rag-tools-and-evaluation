# Lesson 37: Golden Datasets & Retrieval Metrics: Recall@K, MRR, Context Precision & Context Recall

This lesson opens Stage 9, Evaluation, Tracing & Reliability Engineering. It builds a local, deterministic, offline golden dataset and a retrieval metric report.

A golden dataset is a small set of queries with the document ids that should be retrieved. The naive retriever ignores the query and returns a fixed popularity order: invoice-copy, vpn-access, refund-policy. For the password query, Recall@3 is 0.0000.

The lexical retriever scores documents by query-word overlap. For the same password query, reset-password is first, and Recall@3, MRR, context precision, and context recall are all 1.0000.

The report averages four metrics at K = 3:

- Recall@K
- MRR
- Context precision
- Context recall

## Run

```bash
cd stages/stage-09/lesson-37
uv sync
uv run python -m retrieval_metrics.demo --case golden
uv run python -m retrieval_metrics.demo --case naive-q-password
uv run python -m retrieval_metrics.demo --case lexical-q-password
uv run python -m retrieval_metrics.demo --case naive-report
uv run python -m retrieval_metrics.demo --case lexical-report
uv run pytest -q
```

## Files

- `data/corpus.json` — six help-desk documents
- `data/golden.json` — four labeled queries
- `src/retrieval_metrics/retrievers.py` — naive and lexical ranking
- `src/retrieval_metrics/metrics.py` — Recall@K, MRR, context precision, context recall
- `src/retrieval_metrics/report.py` — metric report
