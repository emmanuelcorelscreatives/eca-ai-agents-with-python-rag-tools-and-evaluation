# Lesson 16: Cross-Encoder Reranking

This lab builds on the Lesson 14 hybrid retriever and the Lesson 15 role filter and freshness boost. After those steps, it keeps a short candidate list and reranks that list with a cross-encoder style pair score.

The candidate list for a contractor asking `Can visitors join the staff Wi-Fi?` puts `wifi-visitor-log` first. That chunk repeats the question words, but it only says the help desk logs join requests. The chunk that answers the question, `wifi-visitor`, is candidate 3.

The pair score is a deterministic stand-in for a learned cross-encoder:

`pair_score = shared content terms + 4 if the query asks permission and the chunk states a permission decision - 3 if the query asks permission and the chunk only says a request was logged`

It reads the query and the candidate together. It only reorders the shortlist. It cannot restore a chunk the role filter removed, and it cannot promote a chunk below the cutoff.

## Run

```bash
cd stages/stage-04/lesson-16
uv sync
uv run python -m rerank.demo --view candidates --role contractor --query visitor
uv run python -m rerank.demo --view pair --role contractor --query visitor
uv run python -m rerank.demo --view rerank --role contractor --query visitor
uv run python -m rerank.demo --view rerank --role employee --query visitor
uv run python -m rerank.demo --view candidates --role contractor --query visitor --top 2
uv run python -m rerank.demo --view rerank --role contractor --query visitor --top 2
uv run pytest -v
```

`visitor` is `Can visitors join the staff Wi-Fi?`.

See the course guide `COMMANDS_AND_EXPLANATIONS.md` for the line-by-line explanation.
