# Lesson 21: Milestone 2 — Shipping a Tested, Citation-Verified Hybrid RAG Engine

This lab closes Stage 5, Grounded Generation, Citations & Abstention. It brings together Stages 4 and 5: hybrid retrieval, access control and freshness, reranking, query rewriting, span-level citations, automated verification, and conflict and abstention handling.

A contractor asks `Can a contractor borrow a spare computer?`. The naive engine skips the rewrite, reranks the original wording, and copies the top chunk. That chunk says contractor requests for a spare computer are logged by the help desk, and the citation is `[laptop-request-log:0-69]`.

The engine runs in this order:

1. Rewrite the question when the replacement table applies.
2. Filter by role before ranking, then run hybrid retrieval, reciprocal rank fusion, and the freshness boost.
3. Rerank the top five candidates.
4. Decide: clarify an ambiguous Wi-Fi question, withhold conflicting staff policies, answer a supported span, or abstain.
5. Verify an answer with the Lesson 18 structural checks and the support phrases. If verification fails, withhold the answer.

The engine in this lab is deterministic. It does not call a language model.

## Run

```bash
cd stages/stage-05/lesson-21
uv sync
uv run python -m grounded.demo --view naive --case loaner --role contractor
uv run python -m grounded.demo --view pipeline --case loaner --role contractor
uv run python -m grounded.demo --view engine --case loaner --role contractor
uv run python -m grounded.demo --view engine --case conflict --role employee
uv run python -m grounded.demo --view engine --case ambiguous --role employee
uv run python -m grounded.demo --view engine --case no-evidence --role employee
uv run python -m grounded.demo --view engine --case clear --role employee
uv run python -m grounded.demo --view engine --case stock --role employee
uv run python -m grounded.demo --view engine --case stock --role admin
uv run pytest -v
```

## What the runs show

- The naive loaner answer copies the help-desk log and cites `[laptop-request-log:0-69]`.
- The pipeline rewrites the contractor question and ranks `laptop-loaner` first.
- The engine answers the loaner rule, cites `[laptop-loaner:0-76]`, and verification is supported.
- The staff Wi-Fi question is a conflict, and the answer is withheld.
- The question `How do I join the Wi-Fi?` gets the clarifying question `Are you staff, or a visitor?`
- The parking question abstains with `I don't have verified evidence.`
- The guest network question is answered and cites `[wifi-guest:0-70]`.
- The employee stock-list question abstains because `laptop-admin-stock` is not eligible. The admin receives `[laptop-admin-stock:0-82]`.
- `uv run pytest -v` reports 10 passed.

The Stage 5 mini-challenge is in [challenge/README.md](challenge/README.md), with the solution in [solution/README.md](solution/README.md).

See the course guide [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md) for the commands and the line-by-line explanation.
