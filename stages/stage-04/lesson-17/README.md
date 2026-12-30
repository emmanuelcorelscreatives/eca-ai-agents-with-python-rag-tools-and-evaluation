# Lesson 17: Query Rewriting, Multi-Query Expansion & Diagnosing Why Retrieval Missed the Right Chunk

This lab closes Stage 4. It builds on the Lesson 14 hybrid retriever, the Lesson 15 role filter and freshness boost, and the Lesson 16 reranker.

A contractor asks `Can a contractor borrow a spare computer?`. The answering chunk, `laptop-loaner`, says `Temporary workers receive loaner laptops only after signing equipment forms.` Those policy words do not appear in the question, so `laptop-loaner` is absent from the original result list. The first result is `laptop-request-log`, which repeats contractor, spare, and computer, but only says the help desk logs the request.

Reranking cannot recover the missing chunk, because the reranker only reorders the shortlist it receives.

The rewrite is a deterministic replacement table, not a language model:

- `spare computer` -> `loaner laptop`
- `contractor` -> `temporary worker`
- `borrow` -> `receive`

The rewritten query is `Can a temporary worker receive a loaner laptop?`, and `laptop-loaner` becomes rank 1.

Multi-query expansion keeps the original query and adds the rewrite plus `loaner laptop equipment form`. Each query is retrieved separately, and the ranked lists are fused with reciprocal rank fusion. For a contractor, `laptop-loaner` ranks first after that fusion.

The diagnosis checklist checks, in order: corpus, access, vocabulary, retrieved, cutoff, lookalike, and rewrite. For this miss, the result is `vocabulary mismatch`.

A production system would replace `rewrite_query()` with a local model or an API call that proposes rewrites, and keep the role filter, retrieval, multi-query fusion, and the diagnosis checklist.

## Run

```bash
cd stages/stage-04/lesson-17
uv sync
uv run python -m rewrite.demo --view original --role contractor
uv run python -m rewrite.demo --view rerank --role contractor
uv run python -m rewrite.demo --view rewrite --role contractor
uv run python -m rewrite.demo --view multi --role contractor
uv run python -m rewrite.demo --view diagnose --role contractor
uv run python -m rewrite.demo --view multi --role admin
uv run pytest -v
```

See the course guide `COMMANDS_AND_EXPLANATIONS.md` for the line-by-line explanation.

## Stage 4 mini-challenge

See [challenge/README.md](challenge/README.md). The worked answer is in [solution/README.md](solution/README.md).
