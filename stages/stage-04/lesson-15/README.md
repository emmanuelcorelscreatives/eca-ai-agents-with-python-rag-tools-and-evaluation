# Lesson 15: Pre-Retrieval Access Control and Freshness Boosts

This lab builds on the Lesson 14 hybrid retriever. Each chunk now carries `allowed_roles` and an `updated` date.

The role filter is real metadata filtering. It removes chunks the caller cannot read before BM25 and before the dense ranking, so a forbidden chunk is never scored. Filtering after ranking is shown as the failure: the forbidden chunk is scored and printed before it is dropped.

The freshness boost is a real exponential half-life:

`freshness = 0.5 ** (age_days / 180)`

`boosted = rrf * (1 + 1.0 * freshness)`

It runs after fusion and only on chunks that survived the role filter.

The dense side is still the Lesson 13 concept embedding, a simplified stand-in for a learned embedding model. Replace `embed()` with a sentence-transformers encoder or a local embedding model, and keep cosine ranking, the pre-retrieval filter, and fusion.

## Run

```bash
cd stages/stage-04/lesson-15
uv sync
uv run python -m guard.demo --view open --role contractor --query home
uv run python -m guard.demo --view post --role contractor --query home
uv run python -m guard.demo --view pre --role contractor --query home
uv run python -m guard.demo --view pre --role admin --query home
uv run python -m guard.demo --view fused --role employee --query wifi
uv run python -m guard.demo --view fresh --role employee --query wifi
uv run python -m guard.demo --view pre --role contractor --query wifi
uv run pytest -v
```

`home` is `How can I work from home?`. `wifi` is `office Wi-Fi staff`.

See the course guide `COMMANDS_AND_EXPLANATIONS.md` for the line-by-line explanation.
