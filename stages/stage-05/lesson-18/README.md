# Lesson 18: Grounded Prompting: Enforcing Span-Level Citations Tied to Retrieved Chunk IDs

This lab opens Stage 5, Grounded Generation, Citations & Abstention. It builds on the Lesson 17 retrieval result, where multi-query fusion put `laptop-loaner` first for the contractor question `Can a contractor borrow a spare computer?`.

A fluent answer can still be ungrounded. The naive answer says `Yes, a contractor can borrow a spare computer from the help desk.` It has no citation and no span.

The grounded format has three written lines:

- `ANSWER`: one sentence copied from a retrieved chunk
- `CITATION`: `[chunk_id:start-end]`, where start is inclusive and end is exclusive
- `SPAN`: the exact characters from that chunk between those offsets

The quoted span must equal `text[start:end]`, and the answer must equal the cited span. The grounded answer copies `Temporary workers receive loaner laptops only after signing equipment forms.` and cites `[laptop-loaner:0-76]`.

The checker asks five questions: is a citation present, does it include span offsets, is the chunk ID in the retrieved context, does the quoted span equal the chunk text at those offsets, and does the answer equal the cited span? A chunk-only citation, a citation to the help desk log, and offsets 0 to 20 that do not match the quoted sentence are rejected.

The generator in this lab is deterministic. It does not call a language model. A production system would send the grounded prompt to a model, then still parse and check the citation before showing the answer.

## Run

```bash
cd stages/stage-05/lesson-18
uv sync
uv run python -m grounded.demo --view context --role contractor
uv run python -m grounded.demo --view ungrounded --role contractor
uv run python -m grounded.demo --view prompt --role contractor
uv run python -m grounded.demo --view grounded --role contractor
uv run python -m grounded.demo --view validate --role contractor
uv run python -m grounded.demo --view reject --case chunk-only --role contractor
uv run python -m grounded.demo --view reject --case wrong-chunk --role contractor
uv run python -m grounded.demo --view reject --case bad-offsets --role contractor
uv run pytest -v
```

See the course guide `COMMANDS_AND_EXPLANATIONS.md` for the line-by-line explanation.
