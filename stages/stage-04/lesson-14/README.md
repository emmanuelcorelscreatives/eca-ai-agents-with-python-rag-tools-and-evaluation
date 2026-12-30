# Lesson 14: Hybrid Retrieval with BM25, Dense Vectors, and Reciprocal Rank Fusion

This lab combines a real Okapi BM25 lexical ranking with the Lesson 13 concept embedding, then fuses the two ranked lists with reciprocal rank fusion.

BM25 and reciprocal rank fusion are implemented with the real formulas. The dense side is a simplified stand-in: the hand-written concept list from Lesson 13. In production, replace `embed()` with a learned embedding model and keep the cosine ranking and the same fusion step.

## Run

```bash
cd stages/stage-04/lesson-14
uv sync
uv run python -m hybrid.demo --view bm25 --query home
uv run python -m hybrid.demo --view dense --query home
uv run python -m hybrid.demo --view bm25 --query host
uv run python -m hybrid.demo --view dense --query host
uv run python -m hybrid.demo --view fuse --query home
uv run python -m hybrid.demo --view fuse --query host
uv run python -m hybrid.demo --view fuse --query both
uv run pytest -v
```

`home` is `How can I work from home?`. `host` is `examplecorp.com`. `both` is `printer queue home`.

See the course guide `COMMANDS_AND_EXPLANATIONS.md` for the line-by-line explanation.
